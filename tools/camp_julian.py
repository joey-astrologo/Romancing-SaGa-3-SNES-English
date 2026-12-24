"""Literal Steam event 854 for the private expanded branches experiment."""
from contextlib import closing
from pathlib import Path
import json
import sqlite3
import struct
import subprocess
import tempfile

from . import batch, camp_spruce as spruce, cartridge, directory_trial, event_direct
from . import field_dialogue as field, juniper_bank, name_window, regression as r, sfc, windows
from .remaster import check


PARENT = "2e4154634940c1a918428e159c2b84871d021d8a37a9ef1ed6f35e5365200d7e"
SOURCE = "23353cc66c9750f825fbce43d008e38c59436e021fc2240425f51a69285a56ba"
START,STOP = 0x424C00,0x425000
CODE,MASKS = 0x451100,0x451200
# Intervals include all internal pauses, lookups and leading indentation.
SPEECH = {61311:(0x3C2A0C,0x3C2A24),61327:(0x3C2A32,0x3C2A41),
          61343:(0x3C2A55,0x3C2A65),61350:(0x3C2A6A,0x3C2A74)}
BREAKS = {61311:((5,3),),61327:((),(5,3),(3,)),61343:((),(6,)),61350:((3,),)}


def source_pages():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells = db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE label='openg12' ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==SOURCE and [n for n,_,_ in cells]==list(SPEECH),
              "Unexpected Steam Julian source")
        pages = {}
        for n,raw,text in cells:
            parts = [""]
            for token in json.loads(text):
                if token=="*pause":
                    parts.append("")
                elif token=="*newline":
                    parts[-1]+=" "
                elif token=="*NPCname $06":
                    check(n==61311,"Unexpected Monika")
                    parts[-1]+=db.execute("SELECT unity_en FROM slots WHERE category='characters' AND slot=6").fetchone()[0]
                else:
                    check(not token.startswith("*"),"Unexpected directive")
                    parts[-1]+=token
            if n==61327:
                check("*NPCname $00" in json.loads(raw) and "*NPCname" not in text,"Changed Julian reference")
            if n!=61350:
                check(parts.pop()=="","Missing last pause")
            check(len(parts)==len(BREAKS[n]),"Changed pause count")
            pages[n]=tuple(" ".join(s.split()) for s in parts)
    return pages


def layout():
    pages = {}
    for line,source in source_pages().items():
        pages[line]=[]
        for text,breaks in zip(source,BREAKS[line]):
            rows,words=[],text.split()
            for length in breaks:
                rows.append(" ".join(words[:length]))
                words = words[length:]
            rows.append(" ".join(words))
            check(" ".join(rows)==text and all(0<batch.width(s)<=128 for s in rows),f"Wrong rows {rows}")
            pages[line].append(tuple(rows))
    return pages


def chunks(row):
    return list(cartridge.encode_blocks(row,(batch.width(row)+15)//16,batch.FONT))


def compile_event(rom):
    check(r.sha(rom)==sfc.SHA256,"Expected Japanese Rev 1")
    pages = layout()
    data,bits,pauses,controls = bytearray(),set(),[],{}
    pos = spruce.START
    def emit(parts):
        for block in parts:
            bits.add(START+len(data)+1)
            data.extend(block)
    def copy(stop):
        nonlocal pos
        for pc,op in windows.decode(rom,pos,stop).items():
            controls[pc+0xC00000]=START+len(data)
            data.extend(rom[pc:op.end])
        pos=stop
    for line,(lo,hi) in SPEECH.items():
        copy(lo)
        check(all(op.glyph or op.code in (0x24,0x2C,0x4A) for op in windows.decode(rom,lo,hi).values()),
              "Unexpected operation inside speech")
        for page,rows in enumerate(pages[line]):
            for i,row in enumerate(rows):
                if i or page:
                    data.append(0x24)
                if line!=61311 or i!=2:
                    emit(chunks(row))
                    continue
                check(row=="Monika from harm?" and rom[spruce.NAME:spruce.NAME+2]==b"\x4A\x06",
                      "Changed live Monika")
                lookup=START+len(data)
                data.extend((0x4A,6))
                # The default blends the beginning of 'from' into the last
                # name tile. Other names keep a separate complete suffix.
                normal,edited=chunks(row)[3:],chunks(row.split(" ",1)[1])
                masks=name_window.default_masks(row,batch.FONT,len(normal)+3)[:192]
                data.extend((0x4E,2+sum(map(len,normal))))
                prefix=set(bits)
                emit(normal)
                normal_bits=bits-prefix
                data.extend((0x4E,2+sum(map(len,edited))))
                extra=START+len(data)
                data.extend((0x2C,0x24))
                prefix=set(bits)
                emit(edited)
                edited_bits=bits-prefix
            if line!=61350:
                pauses.append(START+len(data))
                data.append(0x2C)
        pos=hi
    copy(spruce.END)
    end=START+len(data)
    controls[0xFC2A7A]=end
    check(end<=STOP and len(pauses)==6,"Wrong Julian event size")
    return dict(data=bytes(data),lookup=lookup,end=end,masks=masks,bits=bits,pauses=pauses,controls=controls,
                normal=normal_bits,edited=edited_bits,extra=extra)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        args=["-D",f'Resume={(info["lookup"]+2)&65535}',"-D",f'Limit={info["end"]&65535}']
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_julian.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code=(root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Julian guard overflow")
    return code


def build(image):
    check(r.sha(image)==PARENT,"Expected exact 855–857 experiment")
    info = compile_event(r.rom_bytes())
    code = assemble(info)
    cart=bytearray(image)
    for lo,hi in ((START,STOP),(CODE,MASKS+192)):
        check(image[lo:hi]==image[lo-0x400000:hi-0x400000],"Occupied Julian space")
    check(image[0x414980:0x414A00]==bytes(128) and image[0x451060:0x451066]==bytes.fromhex("e2205c905bfa"),
          "Changed bitmap or guard")
    cart[0x451060:0x451066]=bytes.fromhex("5c001145eaea")
    cart[CODE:CODE+len(code)]=code
    cart[MASKS:MASKS+192]=info["masks"]
    cart[START:info["end"]]=info["data"]
    table=directory_trial.TABLE+0x854*event_direct.SLOT.size
    check(event_direct.SLOT.unpack_from(image,table)==(0x8800,0xEF,0x892C),"Changed Alder slot")
    event_direct.SLOT.pack_into(cart,table,START&65535,0x42,info["end"]&65535)
    for p in info["bits"]:
        byte,bit=divmod((p-1)&65535,8)
        cart[juniper_bank.BITMAP+byte]|=1<<bit
    checksum=sum(cart)&65535
    for off in (0xFFDC,0x40FFDC):
        struct.pack_into("<HH",cart,off,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Wrong checksum")
    return bytes(cart)


SHOTS = {27059:"protect",27089:"sense",27149:"safety",27179:"piece",27209:"suppose",
         27239:"again",27271:"hurry"}


def edited_worker(key,library):
    """One-frame player substitution at Monika's lookup on the actual camp map."""
    import ctypes
    from unittest.mock import patch
    original = field.core.opening_state
    press = field.press
    name = bytes.fromhex(spruce.guard.CASES[key]).ljust(8,b"P")
    ptr = None
    old = None
    probe = []
    def observe(addr):
        nonlocal ptr
        ptr = addr
        return original(addr)
    def run(frame,hero):
        nonlocal old
        def current():
            return ctypes.string_at(ptr+0xF000,1)+ctypes.string_at(ptr+0xF300,8)
        def replace(data):
            ctypes.memmove(ptr+0xF000,data[:1],1)
            ctypes.memmove(ptr+0xF300,data[1:],8)
        if frame==27026:
            check(original(ptr)["pc"]=="424C53" and original(ptr)["hero"]==0,"Wrong field lookup")
            old=current()
            probe.append(old.hex())
            replace(b"\x06"+name)
            probe.append(current().hex())
        elif frame==27027:
            check(original(ptr)["pc"]=="7ED56D","Wrong live source")
            probe.append(original(ptr)["name"])
            replace(old)
            probe.append(current().hex())
        return press(frame,hero)
    with patch.object(field.core,"opening_state",observe),patch.object(field,"press",run):
        field.worker("julian",Path(library),{27059:"name",27089:"suffix"})
    (Path.cwd()/"probe.json").write_text(json.dumps(probe))


def assisted(folder,key,image):
    import os
    import sys
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        rom=Path(tmp)/"test.sfc"
        rom.write_bytes(image)
        with (folder/"run.log").open("w") as out:
            subprocess.run([sys.executable,"-B","-m","tools.camp_julian","--worker",key,
                            str(r.CORES/"snes9x_libretro.dylib")],cwd=tmp,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),stdout=out,
                           stderr=subprocess.STDOUT,check=True,timeout=160)
        check(rom.read_bytes()==image,"Changed image")
        for f in [*rom.parent.glob("*.png"),rom.parent/"core.json",rom.parent/"trace.tsv",rom.parent/"probe.json"]:
            f.rename(folder/f.name)
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def capture(root,control,image):
    """Run natural comparisons and all supplemental tests one core at a time."""
    root=Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    field.capture(root/"control","julian",control)
    field.capture(root/"field","julian",image,extra=SHOTS)
    field.capture(root/"aligned","julian",image,extra={27861:"aligned"})
    info=compile_event(r.rom_bytes())
    case=(None,image,None,{"854":{"question":{"resume":info["lookup"]+2}}})
    for key in spruce.guard.CASES:
        spruce.replay(root,key,case,True)
        if key!="default":
            assisted(root/("map-"+key),key,image)


def views(key):
    from . import font, opening_fit
    raw = bytes.fromhex(spruce.guard.CASES[key])
    rom = r.rom_bytes()
    ink = {(14*i+x,y) for i,g in enumerate(raw) for x,y in font.glyph(rom,g)}
    for line,pages in layout().items():
        rows = []
        count = 0
        if line==61311 and raw:
            pages=[(*pages[0][:2],opening_fit.SLOT),("from harm?",)]
        for page in pages:
            for text in page:
                native = text==opening_fit.SLOT
                blocks = (len(raw)*14+15)//16 if native else (batch.width(text)+15)//16
                rows.append((text,count,blocks,ink if native else None))
                count+=blocks+int(native and len(raw)==8)
            yield line,rows[-3:]


def check_pixels(path,lines,y0):
    from . import grant_check, latin
    raw = grant_check.foreground(path)
    wanted = {(x,y+16*i) for i,(text,_,_,native) in enumerate(lines)
              for x,y in (native or latin.compose(text,batch.FONT)[0])}
    actual = {(x,y) for y in range(16*len(lines)) for x in range(128)
              if raw[256*(y+y0)+96+x]}
    check(actual==wanted,f"Incomplete visible lettering {path}")
    return actual


def gaps(pixels):
    cols=sorted({x for x,y in pixels if y>=32})
    return [b-a-1 for a,b in zip(cols,cols[1:]) if b-a>2]


def verify_field(root,info,image):
    from itertools import groupby
    from . import camp_juniper as jun
    old,fresh=root/"control",root/"field"
    before=field.parse(old,"julian")
    _,after=jun.read(fresh,image,"julian",SHOTS)
    check((old/"image.sha256").read_text().strip()==PARENT and
          all(before[t]==after[t] for t in range(5500,26997)) and
          after[26996][4]=="437571" and after[26997][4]=="424C00","Different pre-854 route")
    for k in field.shots("julian").values():
        if k!="after":
            check((old/(k+".png")).read_bytes()==(fresh/(k+".png")).read_bytes(),"Changed earlier capture")
    def tail(states):
        t=next(t for t,s in states.items() if s[4]=="446A83")
        return [(next(g)[0],s) for s,g in groupby(((i,v) for i,v in states.items() if i>=t),key=lambda x:x[1])]
    expected=[(t+(62 if t<27355 else 61),s) for t,s in tail(before)]
    check(tail(after)==expected and after[27596]==("B3E","253",96,1008,"FCC7F0","C7F0",0),
          "Changed field continuation")
    seen={int(v[4],16)+1 for v in after.values()}&info["bits"]
    check(seen==info["bits"]-info["edited"] and
          [t for t,s in after.items() if s[4]=="7ED56D" and t>=26997]==[27026] and
          after[27031][4]=="424C57","Wrong marker or name dispatches")
    intervals=[(27036,27060),(27078,27090),(27123,27150),(27175,27180),(27198,27210),(27228,27240)]
    for pc,(start,end) in zip(info["pauses"],intervals):
        check([i for i,s in after.items() if int(s[4],16)==pc]==list(range(start,end+1)),"Changed Steam waits")
    for name,(line,rows) in zip(SHOTS.values(),views("default")):
        top={61311:135,61327:47,61343:143,61350:137}[line]
        pixels=check_pixels(fresh/(name+".png"),rows,top)
        if line==61311:
            check(gaps(pixels)==[5,5],"Uneven Monika spacing")
    return dict(samples=len(after),markers=len(seen),holds=intervals,screens=len(SHOTS),
                returned=27264,idle=27596)


def verify_room(folder,reference,key,info,digest):
    from . import opening_english, rowan_expansion
    check((folder/"image.sha256").read_text().strip()==digest and
          (reference/"image.sha256").read_text().strip()==rowan_expansion.EXPANDED and
          (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong room image or SRAM")
    trace=r.read_trace(folder)
    original=r.read_trace(reference)
    check(trace[:17]==original[:17] and trace[17]==(14227,"event","854 42 4C00 4E10")
          and trace[-1]==(16500,"done","7"),"Wrong branch")
    raw=bytes.fromhex(spruce.guard.CASES[key]) or spruce.guard.DEFAULT
    check(trace[18]==(14253,"lookup","07 8791A99650505050" if key=="default" else
                      "06 "+raw.ljust(8,b"P").hex().upper()) and
          trace[19][0:2]==(14254,"buffer") and
          trace[19][2].startswith(f"7ED56D {0xD56D+len(raw):04X} 02 424C55 4E10 "+raw.hex().upper()) and
          trace[20]==(14254,"restored","07 8791A99650505050"),"Wrong live Monika name")
    saved="424C55 4E10"
    wanted=[]
    for j in range(1,len(raw)+1):
        tag,repeat=("bold",1) if key=="default" else ("native",15)
        if key=="default" and j==3:
            saved="424C57 4E10"
        line=f"7E{0xD56D+j:04X} {0xD56D+len(raw):04X} 02 {saved} {raw.hex().upper()}"
        wanted.extend([(14253+j,tag,line)]*repeat)
    draws=[(t,k,v[:len(wanted[0][2])]) for t,k,v in trace if k in ("native","bold") and v.startswith("7E")]
    check(draws==wanted,"Different live name bytes, cursor or return")
    calls=[s.split() for s in (folder/"calls.tsv").read_text().splitlines()]
    entry=next(i for i,v in enumerate(calls) if v[3]=="424C53")
    check(calls[entry+2+len(raw)][3:6]==[*saved.split(),"01"],"Incorrect name resume")
    previous=[s.split() for s in (reference/"calls.tsv").read_text().splitlines()]
    before=lambda seq: seq[:next(i for i,v in enumerate(seq) if v[2]=="854")]
    check(before(calls)==before(previous),"Earlier dispatches changed")
    expected_ink=info["bits"]-(info["edited"] if key=="default" else info["normal"])
    draws=[int(v[3],16) for v in (s.split() for s in (folder/"windows.tsv").read_text().splitlines())
           if v[1:3]==["854","glyph"] and v[3].startswith("42")]
    check(draws==sorted(expected_ink),"Wrong branch for name")
    points=info["pauses"].copy()
    if key!="default":
        points.insert(0,info["extra"])
    actual=[(int(v[3],16),int(v[0])) for v in calls if int(v[3],16) in points]
    ticks=[t for _,t in actual]
    expected=[14263,14398,14588,14763,14938,15119] if key=="default" else [
              14256+len(raw),14389,14578,14768,14943,15118,15299]
    check([p for p,_ in actual]==points and ticks==expected,"Wrong pauses")
    ret=next(i for i,v in enumerate(calls) if v[3]=="424E10")
    check(calls[ret][1:8]==["pop","854","424E10","4E10","01","446A83","6A92"] and
          calls[ret+1][3:6]==["446A83","6A92","00"] and
          all(v[6:8]==["446A83","6A92"] for v in calls if v[2]=="854"),"Changed nested return")
    check(all((folder/f"page{i}.bin").read_bytes()==(reference/f"page{i}.bin").read_bytes()
              for i in range(1,30)),"Changed earlier tile buffer")
    for i,((line,rows),tick) in enumerate(zip(views(key),ticks),30):
        texts,starts,blocks,inks=zip(*rows)
        data=(folder/f"page{i}.bin").read_bytes()
        page=spruce.mc.combined.LetteredPage(texts,(),glyphs=batch.FONT)
        stamp=opening_english.verify_tiles(data,page,blocks,starts=starts,name_ink=next((v for v in inks if v),None))
        check(stamp==tick+12 and line!=61350,"Changed page timing")
    delta=543 if key=="default" else 723
    baseline=next(i for i,v in enumerate(previous) if v[3]=="446A83")
    after=previous[baseline:]
    for v in after:
        v[0]=str(int(v[0])+delta)
    check([v[:12] for v in after]==[v[:12] for v in calls[ret+1:]],"Changed continuation")
    return dict(records=len(calls),markers=len(draws),waits=ticks,returned=int(calls[ret][0]))


def verify(root,reference,image):
    from . import camp_juniper as jun
    root=Path(root)
    info=compile_event(r.rom_bytes())
    digest=r.sha(image)
    check(digest=="59fd49e1a5f7987d7db692d19048808793158ea3a767d58966552090f8b5b237" and
          image[START:info["end"]]==info["data"] and image[MASKS:MASKS+192]==info["masks"],
          "Wrong event 854 image")
    result=dict(image=digest,parent=PARENT,bytes=len(info["data"]),markers=len(info["bits"]),
                field=verify_field(root,info,image),mesen={},assisted={})
    _,aligned=jun.read(root/"aligned",image,"julian",{27861:"aligned"})
    normal=field.parse(root/"field","julian")
    check(all(aligned[t]==s for t,s in normal.items()) and
          (root/"control/after.png").read_bytes()==(root/"aligned/aligned.png").read_bytes(),
          "Different aligned field exit")
    for key,s in spruce.guard.CASES.items():
        result["mesen"][key]=verify_room(root/key,Path(reference)/(key+"-trial"),key,info,digest)
        if not s:
            continue
        folder=root/("map-"+key)
        _,states=jun.read(folder,image,"julian",{27059:"name",27089:"suffix"})
        probe=json.loads((folder/"probe.json").read_text())
        check(probe[0]==probe[3]=="00a6a982ae50505050" and probe[1]=="06"+s+"50"*(8-len(s)//2)
              and probe[2].startswith(s.upper()),"Wrong live substitution")
        check(all(normal[t]==states[t] for t in range(5500,27026)) and
              [states[t][4] for t in (27026,27059,27089)]==["7ED56D","424C69","424C7C"] and
              states[27627]==states[27799]==normal[27596],"Changed assisted field route")
        seen={int(v[4],16)+1 for v in states.values()}&info["bits"]
        check(seen==info["bits"]-info["normal"],"Incorrect suffix markers")
        for label,(_,rows) in zip(("name","suffix"),views(key)):
            ink=check_pixels(folder/(label+".png"),rows,135)
            if label=="suffix":
                check(gaps(ink)==[5] and min(x for x,y in ink if y>=32)==1,"Unexpected suffix gap")
        result["assisted"][key]=dict(markers=len(seen),screens=2,idle=27627)
    return result


def gallery(root):
    from base64 import b64encode
    from html import escape
    out=["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Julian at camp · Steam dialogue</title>
<style>
body{background:#18252a;color:#f7f3e7;max-width:1050px;margin:auto;padding:1rem;font:17px/1.55 system-ui}
section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr))}
img{width:100%;image-rendering:pixelated}figure{margin:0}h2{color:#efd58c}
</style><body><h1>Julian at camp</h1>
<p>Full Snes9x frames from the controller route. These speeches use all the English words from Steam.
Monika’s response leaves out Julian’s name in the English source.</p><section>"""]
    def add(folder,title,key):
        data=b64encode((Path(root)/folder/(key+".png")).read_bytes()).decode()
        out.append(f'<figure><img loading="lazy" src="data:image/png;base64,{data}" alt="{escape(title)}">'
                   f'<figcaption>{escape(title)}</figcaption></figure>')
    for (t,key),(line,rows) in zip(SHOTS.items(),views("default")):
        add("field",f"Steam {line} · frame {t}",key)
    add("aligned","The party leaves camp · frame 27861","aligned")
    out.append("</section><h2>Assisted name checks</h2>"
               "<p>These two tests temporarily supply a different name during Monika’s lookup. "
               "The text scrolls once more so the last words have a full row.</p><section>")
    for key,n in (("renamed",3),("custom",8)):
        add("map-"+key,f"{n} characters · name","name")
        add("map-"+key,f"{n} characters · continuation","suffix")
    return "\n".join(out+["</section></body></html>"])


if __name__=="__main__":
    import sys
    check(sys.argv[1]=="--worker","Expected isolated worker")
    edited_worker(sys.argv[2],sys.argv[3])
