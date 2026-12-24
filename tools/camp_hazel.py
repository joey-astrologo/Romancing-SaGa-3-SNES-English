"""Thomas's two live name calls and the trip to Podorui in the 853 branch."""
from contextlib import closing
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from . import alder_build, batch, camp_alder as alder, camp_guard as guard
from . import camp_next as nxt, camp_continued as prev, cartridge, latest, multibank as mb
from . import multibank_check as mc, name_entry, name_window, regression as r, relocation
from . import return_check, selector, windows
from .remaster import check


START,END = 0x2F7414,0x2F7665
LAST,STOP,DEST = 0x2F7F21,0x2F7F93,0x2F892C
THOMAS = bytes.fromhex("95e5a08e")
PLACE = bytes.fromhex("e3d9e5aa83")
QUESTION = ("Can we really","do this,")
ANSWER = ("Worried? You? That's new!","Our trek to","is long, but we'll be fine.","There are few monsters.","You've got this!")
THANKS = "Right. Thanks,"
LINES = (61239,61252,61274)
CASES = {"default":THOMAS,"custom":THOMAS+bytes.fromhex("a982ae8c"),
         "renamed":bytes.fromhex("a6a988"),"latin":name_entry.encode("Luna"),"wide":name_entry.encode("WWWWWWWW")}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en = {n:json.loads(v) for n,v in db.execute("SELECT line,en_cells FROM messages WHERE line IN (61239,61252,61274)")}
        for category,slot,name in (("characters",3,"Thomas"),("places",11,"Podorui")):
            check(db.execute("SELECT archive_en FROM slots WHERE category=? AND slot=?",(category,slot)).fetchone()==(name,),
                  "Changed Thomas or Podorui spelling")
    check(en[61239][:3]==["I'm starting to wonder if we're the right people for this, ","*NPCname $03","."] and
          en[61252][0]=="Worried? You? Hah, never thought I'd see the day." and
          en[61252][3].startswith("We'll be fine.") and "few monsters" in en[61252][8] and
          "Podorui" in en[61252][10] and "self-confidence" in en[61252][13] and
          en[61274][:3]==["You're right as always, ","*NPCname $03",". Thanks."],"Changed Steam source")


def parts(image):
    source()
    def row(line):
        return list(cartridge.encode_blocks(line,(batch.width(line)+15)//16,batch.FONT))
    def block(start,stop,data):
        count = len(windows.decode(image,start,stop))
        check(count>=len(data),f"Too many draws at {start:06X}")
        raw = b"".join(data)+prev.SKIP*(count-len(data))
        check(len(list(return_check.dispatches(raw)))==count,"Changed duration")
        return start,stop,raw
    nl = [b"\x24"]
    return [block(0x2F759C,0x2F75AA,row(QUESTION[0])+nl+row(QUESTION[1])+nl),
            block(0x2F75AC,0x2F75AD,[]),
            block(0x2F75B6,0x2F75C2,row(ANSWER[0])),
            block(0x2F75C3,0x2F75CA,nl+row(ANSWER[1])),
            block(0x2F75CC,0x2F75E9,nl+row(ANSWER[2])+nl+row(ANSWER[3])),
            block(0x2F75EB,0x2F75F4,row(ANSWER[4])),
            block(0x2F75FF,0x2F7606,row(THANKS)+nl),
            block(0x2F7608,0x2F7609,[])]


LOOKUPS = (0xEF75AA,0xEF75CA,0xEF7606)


def replay(root,key,cart,changed):
    folder = root/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    calls = cart[3]["853"]["hazel"]["lookups"] if changed else LOOKUPS
    label = key.split("-")[0]
    name = "" if label=="default" else CASES[label].ljust(8,b"P").hex()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(cart[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_hazel.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF74CF",RS_GUARD_NAME="",
                   RS_GUARD_WAIT="EF7533",RS_HAZEL_CALLS=" ".join(f"{pc:06X}" for pc in calls),
                   RS_HAZEL_PLACE=f"{calls[1]:06X}",RS_HAZEL_NAME=name)
        if len(cart[1])==0x800000:
            for k in ("RS_HAZEL_CALLS","RS_HAZEL_PLACE","RS_GUARD_PC","RS_GUARD_WAIT"):
                env[k] = env[k].replace("EF","43")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==cart[1],"Changed replay image")
    (folder/"image.sha256").write_text(r.sha(cart[1])+"\n")
    print(key,flush=True)


CODE,SUFFIX,LIMIT = 0x2F8C40,0x2F8DA0,0x2F8E00
NEW_END = 0x2F7724
NAMES = (0xEF75CA,0xEF7619,0xEF76C3)


def assemble(actor,limit,*,expanded=False):
    """Extend Alder's nested reader while preserving the 854 branch targets."""
    old,split = alder.assemble(actor,limit,expanded=expanded)
    pc = old.index(bytes.fromhex("ad22d5 c9d174 d062 ad25d5 c96576 f012 8058"))
    # The JSL returns Z for Monika. A custom name without a recognized
    # default takes the original Native branch. Other paths draw directly.
    branch = (bytes.fromhex("ad25d5 c9")+(NEW_END&65535).to_bytes(2,"little")+
              bytes.fromhex("d062 22")+(CODE+mb.BUS).to_bytes(3,"little")+bytes.fromhex("f014 805a eaea"))
    code = old[:pc]+branch+old[pc+18:]
    addr,data = split[-1]
    check(data[-4:]==bytes.fromhex("5c1ca3c6"),"Changed keyboard return")
    split[-1] = (addr,data[:-4]+bytes.fromhex("5c308def"))
    return code,split


def handler(image):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        args = [arg for key,pc in zip(("Question","Town","Thanks"),NAMES) for arg in ("-D",f"{key}={(pc+2)&65535}")]
        subprocess.run(["wla-65816",*args,"-D",f"Limit={NEW_END&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_hazel.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(len(code)==313 and batch.CODES["?"]==29 and batch.CODES["."]==16,"Changed guard or punctuation")
    output = code.ljust(SUFFIX-CODE,b"\xff")
    for text,pos in (("Thomas?",0x2DCAC0),("Thomas.",0x2DCAC0),("Podorui",0x2DC440)):
        masks = name_window.default_masks(text,batch.FONT,3)
        check(image[pos:pos+160]==masks[:160],"Changed shared mask")
        output += masks[160:]
    check(len(output)==LIMIT-CODE and image[CODE:LIMIT]==b"\xff"*len(output),"Occupied name space")
    return output


def free_ranges(image,rows):
    # Reserve the guard as an occupied interval of the EF overflow pool.
    return nxt.free_ranges(image,[*rows,(-1,CODE,LIMIT)])


def compile_event(image):
    for address,command in zip(LOOKUPS,(b"\x4a\x03",b"\x3b\x0b",b"\x4a\x03")):
        pc = address-mb.BUS
        check(image[pc:pc+2]==command,"Changed Thomas or Podorui call")
    blob,changes,pc,added = bytearray(),{},START,set()
    for a,b,data in parts(image):
        blob.extend(image[pc:a])
        dst = mb.BUS+START+len(blob)
        for old,i in zip(windows.decode(image,a,b),return_check.dispatches(data)):
            changes[old+mb.BUS] = dst+i
            if 0x50<=data[i]<=0x5F:
                added.add(dst+i+1)
        for old in range(pc,a):
            changes[old+mb.BUS] = dst+old-a
        blob.extend(data)
        pc = b
    blob.extend(image[pc:END])
    for old in range(pc,END+1):
        changes[old+mb.BUS] = mb.BUS+NEW_END+old-END
    check(len(blob)==NEW_END-START and tuple(changes[p] for p in LOOKUPS)==NAMES and len(added)==50,
          "Wrong Thomas scene layout")
    return bytes(blob),changes,added


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or alder_build.build()
    check(audit.get("alder")==61327 and "alder_hp_parent" in audit and r.sha(base)==audit["sha256"] and
          bytes.fromhex(original["853"]["copy"])==base[START:END] and
          base[0x3D1498:0x3D14A0]==THOMAS+b"P"*4,"Expected Alder")
    check((0x853,START,END) in rows and (0x5F4,LAST,STOP) in rows and
          (0x854,0x2F8800,DEST) in rows and base[STOP:0x2F8000]==b"\xff"*109 and
          base[DEST:LIMIT]==b"\xff"*(LIMIT-DEST),"Wrong EF pool")
    blob,changes,added = compile_event(base)
    growth = NEW_END-END
    actor = original["854"]["alder"]["actor"]
    old,previous = alder.assemble(actor,DEST)
    code,split = assemble(actor,DEST)
    check(base[guard.CODE:guard.CODE+len(code)]==old and
          all(base[pc:pc+len(data)]==data for pc,data in previous),"Changed shared guards")
    routine = handler(base)
    report,events = deepcopy(audit),dict(original)
    event = events["853"] = deepcopy(original["853"])
    event["hazel"] = dict(lines=list(LINES),lookups=NAMES,original=event["copy"],growth=growth)
    event["copy"] = blob.hex()
    for entry in event["passages"]:
        if entry.get("line")==61288:
            entry["relative"] += growth
    updated = []
    for n,a,b in rows:
        if n==0x853:
            b = NEW_END
        elif n==0x5F4:
            a,b = DEST,DEST+STOP-LAST
        elif END<=a<LAST:
            check(b<=LAST,"Unexpected event overlap")
            a,b = a+growth,b+growth
        updated.append((n,a,b))
        report["events"][f"{n:03X}"] = dict(start=f"{mb.BUS+a:06X}",end=f"{mb.BUS+b:06X}",size=b-a)
    moved = set()
    for marker in markers:
        pc = marker-mb.BUS-1
        if START<=pc<END:
            moved.add(changes[marker-1]+1)
        elif END<=pc<LAST:
            moved.add(marker+growth)
        elif LAST<=pc<STOP:
            moved.add(marker+DEST-LAST)
        else:
            moved.add(marker)
    bits = moved|added
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+50 and len(normal)==mb.TABLE-mb.BITMAP,"Wrong markers")
    planned = [(START,blob+base[END:LAST]),(DEST,base[LAST:STOP]),(CODE,routine),
               (guard.CODE,code),split[-1],(mb.BITMAP,normal),(nxt.BITMAP,extra),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(CODE,routine),(DEST,base[LAST:STOP])]
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            spans.append((pos,image[pos:(LAST+growth if pos==START else pos+entry["size"])]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    for n,a,b in updated:
        entry = events.get(f"{n:03X}",{})
        if "copy" in entry:
            check(image[a:b]==bytes.fromhex(entry["copy"]),"Misplaced event")
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["used"][2] += growth-(STOP-LAST)
    report["overflow_used"][2] += STOP-LAST
    report["scripts"] += growth
    report["passages"] += 3
    report["by_bank"]["EF"] += len(added)
    report.update(hazel=61239,hazel_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in free_ranges(image,updated)])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Trial IPS failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,audit,events,*rest = trial
    before = dict(events)
    report = deepcopy(audit)
    event = before["853"] = deepcopy(events["853"])
    old = bytes.fromhex(event["hazel"]["original"])
    parent = bytearray(image)
    parent[START:END] = old
    event["copy"] = old.hex()
    for entry in event["passages"]:
        if entry.get("line")==61288:
            entry["relative"] -= NEW_END-END
    report["events"]["853"] = dict(start="EF7414",end="EF7665",size=END-START)
    mapping = alder.cursor_map((rom,parent,report,before,*rest))
    blob,changed,extra = compile_event(parent)
    check(blob==image[START:NEW_END] and extra<=trial[5],"Changed Thomas exchange")
    mapping["853"] = {k:changed[v] for k,v in mapping["853"].items()}
    return mapping


def run_variant(root,parent,trial,*,controls=None):
    import shutil
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    if controls:
        for key in (*alder.ROUTES,*CASES):
            src = Path(controls)/(key+"-base")
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched Alder control")
            shutil.copytree(src,root/src.name)
    with ThreadPoolExecutor(2) as pool:
        jobs = []
        for cart,changed in (((trial,True),) if controls else ((parent,False),(trial,True))):
            for key in CASES:
                jobs.append(pool.submit(replay,root,key+("-trial" if changed else "-base"),cart,changed))
            for label in alder.ROUTES:
                jobs.append(pool.submit(alder.capture,root,label,cart,not changed))
        for job in jobs:
            job.result()
    nxt.probes(root,trial)
    return verify(root,parent,trial)


def verify_field(root,label,parent,trial):
    old,new = root/(label+"-base"),root/label
    before,after = (alder.field_trace(path,label,cart) for path,cart in ((old,parent),(new,trial)))
    check(before.keys()==after.keys(),"Different field duration")
    for tick,row in before.items():
        if row[0]=="853" and row[5]=="7665":
            check(int(row[4],16)<0xEF759C,"Unexpected Thomas branch on "+label)
            row = (*row[:5],f"{NEW_END&65535:04X}",row[6])
        elif row[5]=="7999" and 0xEF781E<=int(row[4],16)<=0xEF7999:
            growth = NEW_END-END
            row = (*row[:4],f"{int(row[4],16)+growth:06X}",f"{0x7999+growth:04X}",row[6])
        check(row==after[tick],f"Changed {label} at {tick}")
    files = list(old.glob("*.png"))
    for path in files:
        check(path.read_bytes()==(new/path.name).read_bytes(),"Changed "+str(path))
    return dict(frames=len(after),screens=len(files))


def verify_names(trace,key,changed):
    calls = NAMES if changed else LOOKUPS
    limit = NEW_END if changed else END
    native = "07 8791A99650505050"
    expected = []
    seen = []
    for start,pc in zip((14320,14567,14939),calls):
        place = pc==calls[1]
        payload = PLACE if place else CASES[key]
        source = native if place or key=="default" else "03 "+payload.ljust(8,b"P").hex().upper()
        tag = "bold853" if changed and (place or key=="default") else (
               "keyboard853" if not place and key in ("latin","wide") else "kana853")
        saved = f"{pc+2:06X} {limit&65535:04X}"
        name = payload.hex().upper()
        end = f"{0xD56D+len(payload):04X}"
        expected.append((start,"thomas",source))
        expected.append((start+1,"live",f"7ED56D {end} 02 {saved} {name}"))
        for n in range(1,len(payload)+1):
            expected.extend([(start+n,tag,f"{0x7ED56D+n:06X} {end} 02 {saved} {name}")]*
                            (15 if tag=="kana853" else 1))
        close = start+len(payload)+2
        expected.append((close,"returned",f"{saved} 01 {saved} {name}"))
        expected.append((close,"revert",native))
    actual = [(t,k,v) for t,k,v in trace if k in ("thomas","revert","live","returned","bold853","keyboard853","kana853")]
    for (t,k,v),(_,_,target) in zip(actual,expected):
        seen.append((t,k,v[:len(target)]))
    check(len(actual)==len(expected) and seen==expected,"Changed dynamic name, renderer or return on "+key)


def place_ink():
    from . import latin
    return latin.compose(ANSWER[1],batch.FONT)[0] | {(64+x,y) for x,y in latin.compose("Podorui",batch.FONT)[0]}


def word_gaps(ink):
    cols = sorted({x for x,_ in ink})
    return [b-a-1 for a,b in zip(cols,cols[1:]) if b-a>2]


def verify_tiles(folder,key,rom):
    from . import font,grant_check,opening_fit
    names = {"default":"Thomas","wide":"WWWWWWWW","latin":"Luna"}
    count = {"default":4,"wide":5,"latin":2,"custom":7,"renamed":3}[key]
    delay = len(CASES[key])-4
    ink = None if key in names else {(14*i+x,y) for i,g in enumerate(CASES[key]) for x,y in font.glyph(rom,g)}
    tile = mc.opening_english.verify_tiles
    for page,lines,blocks,tick,punct in ((30,QUESTION,(5,3,count),14339,"?"),(34,(THANKS,),(5,count),14958,".")):
        name = names[key]+punct if key in names else opening_fit.SLOT
        expected = mc.combined.LetteredPage((*lines,name),(),glyphs=batch.FONT)
        frame = tile((folder/f"page{page}.bin").read_bytes(),expected,blocks,name_ink=ink)
        check(frame==tick+delay,"Stale Thomas name")
    # Podorui begins at its original independent block boundary. The whole
    # preceding line remains visible until the final explicit scroll.
    place = place_ink()
    rows = (ANSWER[0],opening_fit.SLOT,*ANSWER[2:])
    first = 9+count+int(key=="custom")
    for page,lo,hi,tick in ((31,0,1,14408),(32,0,4,14611),(33,1,5,14763)):
        expected = mc.combined.LetteredPage(rows[lo:hi],(),glyphs=batch.FONT)
        frame = tile((folder/f"page{page}.bin").read_bytes(),expected,(9,9,9,9,6)[lo:hi],
                     slots=14,height=4,starts=tuple(first+9*i for i in range(lo,hi)),name_ink=place)
        check(frame==tick,"Stale Thomas reply")
        if page in (32,33):
            pixels = grant_check.foreground(folder/f"page{page}.png")
            top = 159 if page==32 else 143
            seen = {(x,y) for y in range(16) for x in range(224) if pixels[(top+y)*256+16+x]}
            check(seen==place and word_gaps(seen)==[5,5,5],"Changed Podorui lettering or gaps")


def verify_calls(old,new,parent,key):
    _,moved,_ = compile_event(parent[1])
    before,after = [[line.split() for line in (path/"calls.tsv").read_text().splitlines()] for path in (old,new)]
    check(len(before)==len(after),"Different interpreter dispatch count")
    shift = len(CASES[key])-4
    expected = [(0xEF75CF,14327+shift,14382),(0xEF7605,14396,14562),
                (0xEF7680,14599,14742),(0xEF769D,14751,14922),(0xEF76C8,14946+shift,15102)]
    ticks = {int(row[3],16):int(row[0]) for row in after if row[2]=="853" and row[4]=="7724"}
    check(all(ticks.get(pc)==wait and ticks.get(pc+1)==resume for pc,wait,resume in expected)
          and ticks.get(0xEF7724)==15288,"Changed Thomas input timing")
    for a,b in zip(before,after):
        if a[2]=="853" and a[4]=="7665":
            a[3:5] = [f"{moved[int(a[3],16)]:06X}",f"{NEW_END&65535:04X}"]
        # The first 12 columns retain exact schedule, event, command, caller,
        # window, dimensions and depth. The last two track changed text widths.
        check(a[:12]==b[:12] and (int(a[0])>=14307 or a==b),"Changed interpreter state at "+a[0])
    return len(after)


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    _,_,added = compile_event(parent[1])
    history = []
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        check({f.name for f in folder.glob("*.bin")}=={"guard.bin",*(f"page{n}.bin" for n in range(1,36))},
              "Missing or extra room captures")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete room")
        history.append([(i,k,v.split()[0] if k=="event" else v) for i,k,v in trace
                        if k in ("event","initial","earned","before","after")])
        verify_names(trace,key,changed)
        limit = NEW_END if changed else END
        guard.verify_name_log([(t,k,v.replace(f"EF74D1 {limit&65535:04X}","EF7489 761D")) for t,k,v in trace],"default",True)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        _,seen = mc.observe(folder,cart[1],cart[5],escort_scroll=True,escort_cursor=0xED64BF)
        if changed:
            check(added<=seen,"Missing Thomas draws")
    check(history[0]==history[1],"Changed grants or events")
    records = verify_calls(old,new,parent,key)
    verify_tiles(new,key,trial[0])
    for path in old.glob("*.bin"):
        differs = path.read_bytes()!=(new/path.name).read_bytes()
        check(differs==(path.stem in ("page30","page31","page32","page33","page34")),"Unexpected edit to "+str(path))
    return dict(records=records,draws=len(added),pages=[30,31,32,33,34])


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),"Wrong image")
    cursor_map(trial)
    markers = mc.verify_marker_log(root/"markers",trial[5])
    extra = nxt.verify_probe(root/"overflow",trial[5])
    check(markers["english"]+extra==len(trial[5]),"Missing marker coverage")
    gaps = free_ranges(trial[1],trial[4])
    check([(f"{a:06X}",b-a) for a,b in gaps]==trial[2]["script_gaps"],"Changed script gaps")
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  mesen={key:verify_room(root,key,parent,trial) for key in CASES},
                  routes={label:verify_field(root,label,parent,trial) for label in alder.ROUTES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra,pattern=nxt.verify_probe(root/"pattern",nxt.test_bits()))
    (root/"hazel.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    """Render controller-independent room captures at their original positions."""
    from base64 import b64encode
    from html import escape
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Thomas at camp</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption,a{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Thomas at camp</h1><p>Monika’s escorts are about to set out for Podorui. '
           'The conversation plays in an assisted Mesen room. The fixture redirects a room interaction into '
           'event 852 and lets the original script select this branch of 853. The room scenery and window '
           'positions belong to the test map.</p><p><a href="#names">See the edited names</a></p>']
    def pair(title,key,n):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,suffix in (("Alder","-base"),("Hazel","-trial")):
            data = (Path(root)/(key+suffix)/f"page{n}.png").read_bytes()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{b64encode(data).decode()}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    for n,title in enumerate(("Can we really do this?","Thomas responds","Our trek to Podorui",
                              "The final row scrolls into view","Thanks, Thomas","Thomas’s private doubts"),30):
        pair(title,"default",n)
    out.append('<h2 id="names">Edited names</h2><p>The fixture temporarily supplies the name when the script '
               'looks up Thomas. Latin edits use the existing keyboard renderer. Native edits keep their '
               'original glyphs. The eight-character native edit begins with all four bytes of Thomas’s name.</p>')
    for key,title in (("latin","Luna"),("wide","Eight wide Latin letters"),
                      ("renamed","Three native characters"),("custom","Eight native characters")):
        pair(title+" · question",key,30)
        pair(title+" · thanks",key,34)
    (r.WORK/"camp-hazel-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-hazel-",dir=r.WORK))
    parent = alder_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
