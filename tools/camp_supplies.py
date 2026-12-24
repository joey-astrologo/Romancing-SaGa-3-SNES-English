"""Expanded event 853. Reflow Steam’s supply instructions and Thomas exchange."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from . import batch, camp_hazel, cartridge, directory_trial, event_direct, juniper_bank
from . import name_entry, name_window, regression as r, steam_fidelity
from .remaster import check

SOURCE=0x437414
DEST=0x423000
ENTRY=directory_trial.TABLE+0x853*event_direct.SLOT.size
CODE=0x451400
PARENT="34d07bcb2c80dfa50196be732a2903d269082e254abd1177023133d2b14c86f7"
JULIAN="59fd49e1a5f7987d7db692d19048808793158ea3a767d58966552090f8b5b237"
# Breaks are counts of words for each nonfinal row in one Steam page.
BREAKS={61177:((4,4),(3,3)),61239:((4,4,3),),
        61252:((3,),(5,),(4,),(5,),(),(6,3)),61274:((4,1),)}
RANGES={61177:(0x745a,0x74c5),61239:(0x759c,0x75d0),
        61252:(0x75d8,0x769e),61274:(0x76a8,0x76c9)}


def layout():
    camp_hazel.source()
    out={}
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for key,breaks in BREAKS.items():
            text,=db.execute("SELECT en FROM messages WHERE line=?",(key,)).fetchone()
            chunks=steam_fidelity.expand(text).strip().split("⏸")
            check(not chunks.pop() and len(chunks)==len(breaks),"Changed Steam waits")
            pages=[]
            for part,lengths in zip(chunks,breaks):
                words=part.split()
                rows=[]
                for n in lengths:
                    rows.append(" ".join(words[:n]))
                    words=words[n:]
                rows.append(" ".join(words))
                check(all(rows) and " ".join(rows)==steam_fidelity.wording(part),"Changed words")
                limit=208 if key==61252 else 128
                for line in rows:
                    check(batch.width(line)<=limit,f"Oversize row {line} at {batch.width(line)}")
                # Leave both occurrences of the variable name at the left edge.
                if key==61239:
                    pages.append(rows[:1])
                    rows=rows[1:]
                pages.append(rows)
            steam_fidelity.require_source(steam_fidelity.expand(text)," ".join(s for p in pages for s in p))
            out[key]=pages
    return out


def compile_event(image,markers):
    check(r.sha(image) in (PARENT,JULIAN),"Expected council or literal branch trial")
    check(event_direct.SLOT.unpack_from(image,ENTRY)==(0x7414,0x43,0x7724),"Unexpected 853")
    blob=bytearray()
    bits=set()
    lookups=[]
    waits=[]
    pages=layout()
    pos=0x7414
    moved={}
    def keep(end):
        for i in range(pos,end):
            pc=DEST+len(blob)
            moved[i]=pc
            if 0xef0000+i+1 in markers:
                bits.add(pc+1)
            blob.append(image[0x430000+i])
    for key,(a,b) in RANGES.items():
        keep(a)
        check(image[0x430000+b-1]==0x2c,"Missing pause")
        for page,rows in enumerate(pages[key]):
            for j,line in enumerate(rows):
                if j or page:
                    blob.append(0x24)
                if line=="Thomas.":
                    lookups.append(DEST+len(blob))
                    blob.extend(bytes.fromhex("4a03"))
                    continue
                n=(batch.width(line)+15)//16
                blocks=list(cartridge.encode_blocks(line,n,batch.FONT,limit=14 if key==61252 else 9))
                for i,block in enumerate(blocks):
                    if "Podorui" in line and 6<=i<11:
                        if i==6:
                            check(line=="between here and Podorui, either.","Town moved")
                            lookups.append(DEST+len(blob))
                            blob.extend(bytes.fromhex("3b0b"))
                        continue
                    bits.add(DEST+len(blob)+1)
                    blob.extend(block)
            waits.append(DEST+len(blob))
            blob.append(0x2c)
        pos=b
    keep(0x7724)
    check(len(lookups)==3 and len(waits)==11 and DEST+len(blob)<0x424000,"Bad 853 size")
    check(all(0x50<=blob[p-DEST-1]<=0x5f for p in bits),"Bad 853 markers")
    return bytes(blob),bits,lookups,waits,moved


def build(image,markers):
    blob,bits,calls,waits,moved=compile_event(image,markers)
    cart=bytearray(image)
    end=DEST+len(blob)
    masks=name_window.default_masks(layout()[61252][4][0],batch.FONT,12)[384:704]
    code=name_entry.assemble("camp_supplies")
    check(len(code)<=64 and image[DEST:end]==image[DEST-4194304:end-4194304] and
          image[CODE:CODE+384]==image[CODE-4194304:CODE+384-4194304],"Occupied trial space")
    cart[CODE:CODE+len(code)]=code
    cart[CODE+64:CODE+384]=masks
    cart[DEST:end]=blob
    event_direct.SLOT.pack_into(cart,ENTRY,DEST&65535,0x42,end&65535)
    for pc in bits:
        byte,bit=divmod((pc-1)&65535,8)
        offset=juniper_bank.BITMAP+byte
        check(not cart[offset]&(1<<bit),"Duplicate glyph")
        cart[offset]|=1<<bit
    def swap(start,stop,previous,new):
        old=bytes.fromhex(previous)
        check(cart[start:stop].count(old)==1 and len(old)==len(new),"Unrecognized guard "+previous)
        pc=cart.index(old,start,stop)
        cart[pc:pc+len(old)]=new
    def cmp(value):
        return b"\xc9"+struct.pack("<H",value&65535)
    if r.sha(image)==JULIAN:
        # Route only the new 853 slot from the existing bank 42 fallback.
        # The depth and bank checks happen before the jump at 45:1060.
        # Preserve the other three names and the earlier Julian fallback.
        check(cart[0x45001d:0x450025]==bytes.fromhex("c220 ad1bd5 c95308"),
              "Wrong 853 guard entry")
        swap(0x451060,0x451066,"5c001145",bytes.fromhex("5ca01545"))
        gate=bytes.fromhex("ad1bd5 c95308 d004 5c1d0045 5c001145")
        check(cart[0x4515a0:0x4515b0]==image[0x515a0:0x515b0],"Occupied name fallback")
        cart[0x4515a0:0x4515b0]=gate
    else:
        swap(0x450000,0x450010,"c943",b"\xc9\x42")
    swap(0x450018,0x450040,"c92477",cmp(end))
    swap(0x2f8c40,0x2f8c58,"c9d174",cmp(moved[0x74d1]))
    for old,new in zip(("c9cc75","c91b76","c9c576"),calls):
        swap(0x2f8c40,0x2f8c58,old,cmp(new+2))
    # Both replies now end the name with a period, including on the keyboard.
    swap(0x2f8c58,0x2f8d30,"a2a08d",bytes.fromhex("a2c08d"))
    swap(0x2f8c58,0x2f8d30,"c90300b005",bytes.fromhex("5c001445ea"))
    for old,new in (("c94300",cmp(0x42)),("c92477",cmp(end)),("c9cc75",cmp(calls[0]+2)),
                    ("c9c576",cmp(calls[2]+2)),("a91d00",bytes.fromhex("a91000"))):
        swap(0x2f8d30,0x2f8d75,old,new)
    total=sum(cart)&65535
    for address in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,address,total^65535,total)
    check(sum(cart)&65535==total,"Wrong checksum")
    return bytes(cart)


def replay(folder,image,compiled,key):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    calls=compiled[2]
    moved=compiled[4]
    name="" if key=="default" else camp_hazel.CASES[key].ljust(8,b"P").hex()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="18500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_hazel.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC=f"{moved[0x74cf]:06X}",
                   RS_GUARD_NAME="",RS_GUARD_WAIT=f"{moved[0x7533]:06X}",
                   RS_HAZEL_CALLS=" ".join(f"{pc:06X}" for pc in calls),
                   RS_HAZEL_PLACE=f"{calls[1]:06X}",RS_HAZEL_NAME=name)
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==image,"Changed replay image")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def visible(folder,key,stops):
    from . import font,grant_check,latin
    names={"default":"Thomas.","latin":"Luna.","wide":"WWWWWWWW."}
    if key in names:
        ink=latin.compose(names[key],batch.FONT)[0]
    else:
        rom=r.rom_bytes()
        ink={(x+14*i,y) for i,g in enumerate(camp_hazel.CASES[key]) for x,y in font.glyph(rom,g)}
    n=27
    hits=[]
    for line,pages in layout().items():
        if line==61239:
            n+=1
        x0,y0,height,width={61177:(16,31,3,128),61252:(16,143,4,208)}.get(line,(96,47,3,128))
        history=[]
        for rows in pages:
            n+=1
            history.extend(rows)
            expected={(x,y+16*j) for j,s in enumerate(history[-height:]) for x,y in
                      (ink if s=="Thomas." else latin.compose(s,batch.FONT)[0])}
            pixels=grant_check.foreground(folder/f"page{n}.png")
            seen={(x,y) for x in range(width) for y in range(16*height)
                  if pixels[256*(y0+y)+x0+x]}
            check(expected==seen,f"Unexpected ink {key} page {n}, {len(expected^seen)} pixels")
            tick=int.from_bytes((folder/f"page{n}.bin").read_bytes()[:2],"little")
            check(tick==stops[len(hits)]+12,"Capture timing changed")
            if n==37:
                town={(x,y-48) for x,y in seen if y>=48}
                check(camp_hazel.word_gaps(town)==[5]*4,"Uneven Podorui line")
            hits.append(n)
    return hits


def verify_one(folder,reference,image,compiled,key):
    blob,bits,calls,waits,moved=compiled
    check((folder/"image.sha256").read_text().strip()==r.sha(image) and
          (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong Thomas image or save")
    check(image[DEST:DEST+len(blob)]==blob,"Mismatched 853")
    old=r.read_trace(reference)
    trace=r.read_trace(folder)
    grants={"initial","earned","before","after"}
    check([x for x in trace if x[1] in grants]==[x for x in old if x[1] in grants]
          and len([x for x in trace if x[1] in grants])==4,"Supply changes")
    check(trace[-3:]==[(16448,"event","B35 FC C718 C722"),(16451,"event","B3A FC C784 C7B4"),
                      (18500,"done","7")],"Changed 853 exit")
    check([int(v.split()[0],16) for _,k,v in trace if k=="returned"]==[p+2 for p in calls]
          and [v for _,k,v in trace if k=="revert"]==["07 8791A99650505050"]*3,
          "Incorrect name calls or leaked edits")
    check((folder/"page30.bin").read_bytes()[2:]==(reference/"page29.bin").read_bytes()[2:]
          and (folder/"page40.bin").read_bytes()[2:]==(reference/"page35.bin").read_bytes()[2:],
          "Changed adjacent passage")
    rows=[line.split() for line in (folder/"windows.tsv").read_text().splitlines()]
    markers=[int(s[3],16) for s in rows if s[2]=="glyph" and s[3].startswith("423")]
    check(markers==sorted(bits),"Missing or repeated glyphs")
    stops=[int(s[0]) for s in rows if s[2]=="step" and int(s[3],16) in waits and s[4]=="2C"]
    check(len(stops)==11,"Missing pauses")
    return dict(stops=stops,pages=visible(folder,key,stops),markers=len(markers),exit=16448)


def verify(root,reference,image,markers):
    compiled=compile_event(image,markers)
    trial=build(image,markers)
    results={k:verify_one(root/k,reference/(k+"-trial"),trial,compiled,k) for k in camp_hazel.CASES}
    data=dict(image=r.sha(trial),source=r.sha(image),lines=list(BREAKS),bytes=len(compiled[0]),
              cases=results,word_gaps=[5]*4)
    (root/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    return data


def gallery(root,reference):
    import base64
    from html import escape
    page=['''<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Supplies and Thomas · 853</title>
<style>
body{margin:auto;max-width:1180px;background:#f4efe4;color:#153a33;font:17px/1.55 system-ui;padding:22px}
h1{font:44px Georgia;margin:8px 0}h2{font:30px Georgia;margin:38px 0 8px}a{color:#00624d}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:14px}
figure{padding:10px;margin:0;background:#153a33;color:#f8fffb;border-radius:6px}
img{width:100%;image-rendering:pixelated}figcaption{font-size:14px;padding:2px 4px}
small{color:#895317;font-weight:bold}p{max-width:78ch}nav{padding:12px;background:#fff9eb}
</style><small>PRIVATE COMPARISON &nbsp; / &nbsp; EVENT 853</small>
<h1>Supplies and the road to Podorui</h1>
<p>Four earlier adaptations restored to the Steam wording. These are real Mesen captures from the assisted camp route. The game grants the same items on the same frames. The longer replies add five stops and 900 frames on this input schedule.</p>
<nav><a href="#supply">Supplies</a> · <a href="#question">The question</a> ·
<a href="#reply">Thomas’s reply</a> · <a href="#thanks">Thanks</a> · <a href="#names">Edited names</a></nav>''']
    def shots(pairs):
        page.append("<section>")
        for path,label in pairs:
            data=base64.b64encode(path.read_bytes()).decode()
            page.append(f'<figure><img alt="{escape(label)}" src="data:image/png;base64,{data}"><figcaption>{escape(label)}</figcaption></figure>')
        page.append("</section>")
    for key,title,line,before,after in (
            ("supply","Mikhail’s supplies",61177,[28],[28,29]),
            ("question","The question",61239,[30],[31,32]),
            ("reply","Thomas’s reply",61252,[31,32,33],list(range(33,39))),
            ("thanks","Thanks",61274,[34],[39])):
        page.append(f'<h2 id="{key}">{title}</h2><small>STEAM {line}</small>')
        if line==61252:
            page.append('<p>The earlier version uses the approved “Our trek to Podorui.” The full Steam sentence ends on the fifth stop. All four spaces in “between here and Podorui, either.” measure five pixels.</p>')
        shots([(reference/"default-trial"/f"page{i}.png",f"Rowan · {j+1} of {len(before)}") for j,i in enumerate(before)])
        shots([(root/"default"/f"page{i}.png",f"Full Steam · {j+1} of {len(after)}") for j,i in enumerate(after)])
    page.append('<h2 id="names">Edited names</h2><p>Each test temporarily replaces the player name just for the lookup. The Latin keyboard retains the period. The native Japanese reader keeps its existing punctuation behavior.</p>')
    for key,title in (("latin","Luna"),("wide","Eight W characters"),("renamed","Native three-character name"),
                      ("custom","Native eight-character name")):
        shots([(root/key/f"page{i}.png",title+" · "+label) for i,label in [(32,"Question"),(39,"Thanks")]])
    return "\n".join(page)+"</html>\n"


def check_combination(root,reference,image,markers):
    """Exercise both the original-map 854 call and the assisted Thomas branch."""
    from itertools import groupby
    from . import camp_julian, field_dialogue as field, grant_check, latin
    check(r.sha(image)==JULIAN,"Expected restored Julian")
    trial=build(image,markers)
    compiled=compile_event(image,markers)
    result=dict(sha256=r.sha(trial),thomas=verify_one(root/"default",reference/"default-trial",
                                                     trial,compiled,"default"))
    before=field.parse(r.WORK/"camp-julian"/JULIAN[:8]/"field","julian")
    for folder in ("panes","julian"):
        check((root/folder/"image.sha256").read_text().strip()==r.sha(trial),"Wrong combined control")
    after=field.parse(root/"panes","julian")
    check(after==field.parse(root/"julian","julian") and len(after)==22300 and
          all(before[t]==s for t,s in after.items() if t<26830),"Changed lead into 853")
    def transitions(trace,start):
        return [s for s,_ in groupby(v for t,v in trace.items() if t>=start)]
    journey=transitions(after,27057)
    check(after[26830][4]=="423000" and after[27057][4]=="424C00" and len(journey)==166 and
          transitions(before,26997)==journey and
          after[27658]==before[27596]==("B3E","253",96,1008,"FCC7F0","C7F0",0),
          "Changed Julian route after the extra supply page")
    for name,rows in zip(("supply","equip"),layout()[61177]):
        pixels=grant_check.foreground(root/"panes"/(name+".png"))
        actual={(x,y) for y in range(48) for x in range(128) if pixels[(y+31)*256+x+16]}
        check(actual=={(x,y+16*i) for i,s in enumerate(rows) for x,y in latin.compose(s,batch.FONT)[0]},
              "Missing supplies on the field")
    for name,(line,rows) in zip(camp_julian.SHOTS.values(),camp_julian.views("default")):
        ink=camp_julian.check_pixels(root/"panes"/(name+".png"),rows,
                                     {61311:135,61327:47,61343:143,61350:137}[line])
        if line==61311:
            check(camp_julian.gaps(ink)==[5,5],"Changed Monika spacing")
    result["field"]=dict(samples=len(after),entry=26830,julian=27057,transitions=len(journey),idle=27658)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
