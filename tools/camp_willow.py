"""Translate Mikhail's defense of Count Leonid and his question to Monika."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from html import escape
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from . import maple_build, camp_maple as maple, camp_request as escort, batch
from . import camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, selector, storage
from .remaster import check

CODE,MASKS,LAST = 0x2DC700,0x2FD251,0x2F822F
START,FIRST,STOP = 0x2D609B,0x2D6672,0x2D6698
TEXT = ("Don't be so quick to judge.","Count Leonid is more trustworthy","than most humans.","any qualms?")
BLOCKS = (9,12,7,4)
NAMES = {254:("Count","23182166"),8:("Leonid","ab8697e5d9"),6:("Monika","a49787")}
LOOKUPS = dict(count=0xED6679,leonid=0xED6677,willow=0xED6691)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        defs = []
        for label,key in (("CountAddr","count"),("LeonidAddr","leonid"),("Actor","actor")):
            defs.extend(["-D",f"{label}={info[key]&65535}"])
        subprocess.run(["wla-65816",*defs,"-o","name.o",r.ROOT/"asm/camp_willow.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=224,"Name guard too large")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=60972").fetchone())
        free = storage.runs(rom,storage.reserved(db,rom,audit),minimum=64)
        for slot,(label,encoded) in NAMES.items():
            name,at,data = db.execute("SELECT unity_en,offset,raw FROM slots WHERE category='characters' AND slot=?",(slot,)).fetchone()
            check(name==label and base[at:at+8]==data==bytes.fromhex(encoded).ljust(8,b"P"),"Changed "+label)
    for start,size in ((CODE,224),(MASKS,384),(LAST,64)):
        check(any(a<=start and b>=start+size for a,b in free) and base[start:start+size]==b"\xff"*size,
              f"New storage occupied at {start:X}")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c809bed") and
          base[FIRST:STOP+1]==rom[0x3C26A1:0x3C26C8],"Changed speech or hook")
    check([x for x in ja if x.startswith("*NPCname")]==["*NPCname $08","*NPCname $FE","*NPCname $06"]
          and ja.count("*pause")==2 and en[0].startswith(TEXT[0][:-1]) and en[2:5]==["*NPCname $FE"," ","*NPCname $08"]
          and "He is a trustworthy ally... More so than most humans." in en
          and ", I trust you have no objections?" in en,"Changed Steam text")
    body = bytearray()
    draws = set()
    def row(i,skip=0):
        for data in list(cartridge.encode_blocks(TEXT[i],BLOCKS[i],batch.FONT,limit=14))[skip:]:
            draws.add(len(body)+1)
            body.extend(data)
    row(0)
    body.extend(bytes.fromhex("24 4afe"))
    count = len(body)
    body.extend(bytes.fromhex("4a08"))
    leonid = len(body)
    row(1,7)
    body.append(0x24)
    row(2)
    pause = len(body)
    body.extend(bytes.fromhex("2c24 4a06"))
    actor = len(body)
    body.extend(bytes.fromhex("4e01e8"))
    row(3)
    return bytes(body),draws,dict(count=count,leonid=leonid,actor=actor,pause=pause)


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or maple_build.build()
    check(audit.get("maple")==60989 and r.sha(base)==audit["sha256"] and "maple_menu_parent" in audit,"Expected Maple")
    body,draws,offsets = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    info = dict(line=60972,body=body.hex(),growth=growth,relative=FIRST-START,
                **{k:place+v+mb.BUS for k,v in offsets.items()})
    code = assemble(info)
    masks = name_window.default_masks(TEXT[1],batch.FONT,12)[:7*64]
    check(0<growth<=155 and base[first:START]==b"\xff"*growth and len(draws)==25,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"],event["maple"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    for pos,routine in maple.name_code(event):
        check(base[pos:pos+len(routine)]==routine,"Changed earlier name renderer")
    maple.shift_names(event,-growth)
    event["willow"] = info
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+25 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    spans = [(CODE,code),(MASKS,masks[:384]),(LAST,masks[384:])]
    planned = [*spans,(prev.HOOK,bytes.fromhex("5c00c7ed")),*maple.name_code(event),
               (first,data),(mb.BITMAP,normal),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            spans.append((pos,image[pos:pos+entry["size"]]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    gaps = nxt.free_ranges(image,updated)
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["scripts"] += growth
    report["used"][1] += growth
    report["by_bank"]["ED"] += len(draws)
    report["passages"] += 1
    report.update(willow=60972,willow_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["willow"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed question")
    staged = bytearray(image)
    staged[START:FIRST] = image[START-n:FIRST-n]
    staged[FIRST:STOP] = rom[0x3C26A1:0x3C26C7]
    before = dict(events)
    before["852"] = deepcopy(events["852"])
    maple.shift_names(before["852"],n)
    moved = maple.cursor_map((rom,staged,report,before,*rest))
    pairs = {0xED6672:0xED6672-n,0xED6677:info["leonid"]-2,0xED6679:info["count"]-2,0xED667B:info["leonid"],
             0xED668F:info["pause"],0xED6690:info["pause"]+1,0xED6691:info["actor"]-2,0xED6693:info["actor"]}
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6790,julian=26110,khalid=23860)


def extra(hero):
    return {**maple.extra(hero),WAITS[hero]+10:"leonid",WAITS[hero]+43:"agree"}


def capture(root,label,cart,control=False):
    hero = label.split("-")[0]
    field.capture(root/(label+("-base" if control else "")),hero,cart[1],
                  extra=extra(hero),defer=label.endswith("-late"))


def lookups(cart,changed):
    if not changed:
        return LOOKUPS
    info = cart[3]["852"]["willow"]
    return dict(count=info["count"]-2,leonid=info["leonid"]-2,willow=info["actor"]-2)


def replay(root,key,source,changed,*,watch=False):
    folder = root/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    name = guard.CASES[key.split("-")[0]]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(source[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_willow.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE=f"{source[3]['852']['north']['place']-2:06X}",RS_ACTOR=f"{source[3]['852']['greeting']['actor']-2:06X}",
                   RS_CAMP_SINON=f"{source[3]['852']['vale']['place']-2:06X}",
                   RS_CEDAR=f"{source[3]['852']['cedar']['place']-2:06X}",
                   RS_MAPLE=f"{source[3]['852']['maple']['actor']-2:06X}",
                   RS_WILLOW=" ".join(f"{pc:06X}" for pc in lookups(source,changed).values()),
                   RS_BROOK=" ".join(f"{i-2:06X}" for i in source[3]["852"]["brook"]["resumes"]),
                   RS_GROVE=f"{source[3]['852']['grove']['actor']-2:06X}",
                   RS_GODWIN=f"{source[3]['852']['north']['godwin']-2:06X}",
                   RS_NORTH=f"{source[3]['852']['north']['actor']-2:06X}")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_willow_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Maple accessed the new allocation or did not finish")
    (folder/"image.sha256").write_text(r.sha(source[1])+"\n")
    print(key,flush=True)


def run_variant(root,parent,trial,*,controls=None):
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(2) as pool:
        jobs = []
        carts = ((trial,True),) if controls else ((trial,True),(parent,False))
        for data,changed in carts:
            jobs.extend(pool.submit(capture,root,k,data,not changed) for k in guard.ROUTES)
        for key in guard.CASES:
            jobs.extend(pool.submit(replay,root,key+("-trial" if changed else "-base"),data,changed,
                                    watch=not changed and key=="default")
                        for data,changed in carts)
        for job in jobs:
            job.result()
    nxt.probes(root,trial)
    if controls:
        import shutil
        for label in (*guard.ROUTES,*guard.CASES):
            src = Path(controls)/(label+"-base")
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Maple run")
            shutil.copytree(src,root/src.name)
    return verify(root,parent,trial)


def field_trace(folder,hero,cart):
    check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong cartridge")
    data = json.loads((folder/"core.json").read_text())
    expected = {str(t):n for t,n in {**field.shots(hero),**extra(hero)}.items()}
    check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected and
          data["state"].keys()==expected.keys() and data["frames"]==max(field.shots(hero))
          and all(v["hero"]==field.HEROES[hero][1] for v in data["state"].values()) and
          {p.stem for p in folder.glob("*.png")}==set(expected.values()),"Wrong route or captures")
    return field.parse(folder,hero)


def stream(cart,changed,part,key="default"):
    """Predict every source or compiled instruction, including nested WRAM dispatches."""
    from . import windows
    image = cart[1]
    pause = cart[3]["852"]["willow"]["pause"]-mb.BUS if changed else 0x2D668F
    start = FIRST-(cart[3]["852"]["willow"]["growth"] if changed else 0)
    pc,end = (start,pause) if part==0 else (pause+1,STOP)
    check(image[end]==0x2C,"Missing input pause")
    stock = {} if changed else windows.decode(image,pc,end)
    length = len(guard.CASES[key])//2 or 3
    calls = []
    seq = []
    while pc<end:
        seq.append((f"{pc+mb.BUS:06X}","6A92"))
        op = image[pc]
        if op==0x4A:
            slot = image[pc+1]
            check(slot in NAMES,"Unknown actor")
            calls.append(slot)
            offsets = {254:(0,2,4),8:range(6),6:range(length+1)}[slot]
            seq.extend((f"{0x7ED56D+i:06X}",f"{0xD56D+offsets[-1]:04X}") for i in offsets)
            pc += 2
            if changed and slot==6:
                check(image[pc:pc+3]==bytes.fromhex("4e01e8"),"Wrong comma path")
                pc += 2*(key!="default")
        elif not changed:
            pc = stock[pc].end
        elif op in (0x24,0xE8,0x4E):
            pc += 3 if op==0x4E else 1
        else:
            check(0x50<=op<=0x5F,"Unexpected block")
            pc += 1
            while 128<=image[pc]<128+len(batch.FONT):
                pc += 1
    check(calls==([6] if part else [254,8] if changed else [8,254]),"Wrong title or actor order")
    check(pc==end and len(seq)==(8+length if part else 34),"Changed question timing")
    return seq


class Page:
    def __init__(self,part,custom=None,length=0):
        self.lines = (0,1,2,3) if part else (0,1,2)
        self.custom = custom
        self.length = length

    def ink(self,line):
        if line=="":
            return set()
        if line==3:
            name = latin.compose("Monika,",batch.FONT)[0] if self.custom is None else self.custom
            offset = {0:48,3:64,8:128}[self.length]
            return name | {(x+offset,y) for x,y in latin.compose(TEXT[3],batch.FONT)[0]}
        return latin.compose(TEXT[line],batch.FONT)[0]


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    info = trial[3]["852"]["willow"]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        first = info["pause"] if changed else 0xED668F
        for part,(offset,end,wait) in enumerate(((-34,21,first),(21,51,0xED6698))):
            seq = stream(cart,changed,part)
            check([trace[t][4:6] for t in range(tick+offset,tick+offset+len(seq))]==seq and
                  [t for t,row in trace.items() if row[4]==f"{wait:06X}" and row[5]=="6A92"]==
                  list(range(tick+offset+len(seq),tick+end)),"Changed speech or wait "+label)
        check(trace[tick+51][4]=="ED6699" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed final advance or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-34<=t<tick+51:
            pair = after[t][4:6]
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-info['growth']:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("leonid","agree","brother"):
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        part = path.stem!="leonid"
        mc.longer_check.verify_ink(target,dict(line=60972,height=4),Page(part),16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,15,240,79 if part else 63))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick,tick+32],resumes=[tick+21,tick+51])


def verify_names(trace,key,changed,cart):
    seen,others = [],[]
    for t,k,v in trace:
        if k.startswith("request-"):
            parts = v.split()
            if parts[0] in LOOKUPS:
                seen.append((t,k,v))
                continue
            if changed and parts[0]!="maple":
                for i in (1,4):
                    if parts[i].startswith("ED"):
                        parts[i] = f"{int(parts[i],16)+cart[3]['852']['willow']['growth']:06X}"
                v = " ".join(parts)
        others.append((t,k,v))
    maple.verify_names(others,key,True)
    expected = []
    actors = lookups(cart,changed)
    order = (("count",10619,254),("leonid",10623,8)) if changed else (("leonid",10614,8),("count",10621,254))
    for label,tick,slot in (*order,("willow",10784,6)):
        custom = slot==6 and key!="default"
        name = (guard.CASES[key] if custom else NAMES[slot][1]).upper()
        length = len(name)//2
        end = 0xD56D+length
        resume = actors[label]+2
        bold = changed and not custom
        def add(t,tag,pc,limit,depth):
            value = f"{label} {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
            expected.append((t,"request-"+tag,value))
        add(tick,"buffer",0x7ED56D,end,1)
        if changed and custom:
            resume += 2
        glyphs = range(2,5,2) if slot==254 else range(1,length+1)
        for i,offset in enumerate(glyphs):
            for _ in range(1 if bold else 15):
                add(tick+i,"bold" if bold else "native",0x7ED56D+offset,end,1)
        add(tick+1+len(glyphs),"return",resume,0x6A92,0)
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Wrong title, name or return")


def verify_calls(rows,cart,changed,key):
    expected = []
    info = cart[3]["852"].get("willow")
    for part,start in enumerate((10608,10782)):
        seq = stream(cart,changed,part,key)
        expected.extend((start+i,"pop" if pc=="7E"+end else "step",pc,end)
                        for i,(pc,end) in enumerate(seq))
        stop = 0xED6698 if part else info["pause"] if changed else 0xED668F
        expected.append((start+len(seq),"step",f"{stop:06X}","6A92"))
    expected.append((10962,"step","ED6699","6A92"))
    # The native comma consumes a separate tile for the shorter edited name.
    # Validate the cursor in each case before comparing the rest of the scene.
    if changed:
        cursor = {"default":"0307","renamed":"0308","custom":"030C"}[key]
        last = [cursor,"0E"]
    else:
        last = ["030C","06"] if key=="custom" else ["0307","00"]
    actual,other = [],[]
    for row in rows:
        t = int(row[0])
        if t in (10642,10782):
            check(row[12:]==(["0207","0E"] if changed else ["0209","0C"]),"Wrong third row")
        if t in (10793+5*(key=="custom"),10962,10963):
            check(row[12:]==last,"Wrong last row")
        if 10608<=t<=10962:
            actual.append((t,row[1],row[3],row[4]))
            check(row[2]=="852" and row[9:12]==["40","01","040E"],"Changed question window")
            continue
        row = list(row)
        if changed:
            for i in (3,6):
                addr = int(row[i],16)
                if START-info["growth"]+mb.BUS<=addr<FIRST-info["growth"]+mb.BUS:
                    row[i] = f"{addr+info['growth']:06X}"
            if t>10962 and int(row[6],16)==info["actor"]+2*(key!="default"):
                row[6] = "ED6693"
        if t==10963:
            row = row[:12]
        other.append(row)
    check(actual==expected,"Changed question dispatches")
    return other


def verify_tiles(folder,key):
    length = len(guard.CASES[key])//2
    extra = {0:0,3:1,8:5}[length]
    custom = escort.native_row(folder/"page1.png",111) if length else None
    for i,(counts,tick) in enumerate(((BLOCKS[:3],10654),((*BLOCKS[:3],7+extra),10805+5*(length==8)))):
        page = Page(i,custom,length)
        data = (folder/f"page{i+14}.bin").read_bytes()
        frame = mc.opening_english.verify_tiles(data,page,counts,slots=14,height=4,starts=(2,11,23,30))
        check(frame==tick,"Stale question capture")
        mc.longer_check.verify_ink(folder/f"page{i+14}.png",dict(line=60972,height=4),page,16,111,14)


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories,calls,records = [],[],[]
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room cartridge")
        expected = {"guard.bin"} | {f"page{i}.bin" for i in range(1,36)}
        check({f.name for f in folder.glob("*.bin")}==expected,"Missing or extra room snapshot")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        histories.append([(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace
                          if not k.startswith("request-")])
        verify_names(trace,key,changed,cart)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        markers = cart[5]
        cursor = 0xED659B-(cart[3]["852"]["willow"]["growth"] if changed else 0)
        _,seen = mc.observe(folder,cart[1],markers,escort_scroll=True,escort_cursor=cursor)
        prev.loanne.verify_place(folder,(*cart[:5],markers-{cursor}),True)
        if changed:
            check(len({p for p in seen if 0xED661A<p<0xED6698})==25,"Missing question draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed,key))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    verify_tiles(new,key)
    for f in old.glob("*.bin"):
        if f.name not in ("page14.bin","page15.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[10642,10793+5*(key=="custom")],resumes=[10782,10962],records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Maple read new storage")
    cursor_map(trial)
    markers = mc.verify_marker_log(root/"markers",trial[5])
    extra_hits = nxt.verify_probe(root/"overflow",trial[5])
    check(extra_hits+markers["english"]==len(trial[5]),"Missing marker coverage")
    gaps = nxt.free_ranges(trial[1],trial[4])
    check([(f"{a:06X}",b-a) for a,b in gaps]==trial[2]["script_gaps"],"Changed script gaps")
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  routes={k:verify_field(root,k,parent,trial) for k in guard.ROUTES},
                  mesen={k:verify_room(root,k,parent,trial) for k in guard.CASES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra_hits,pattern=nxt.verify_probe(root/"pattern",nxt.test_bits()))
    (root/"willow.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    from base64 import b64encode
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Mikhail defends Count Leonid</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Mikhail defends Count Leonid</h1><p>War camp · line 60972</p><p>'
           'The question and reply now read together. Both title and name are looked up in English order. '
           'The field comparisons use identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,label in (("Maple",a),("Willow",b)):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            data = b64encode(path.read_bytes()).decode()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{data}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    for name in guard.ROUTES:
        pair(name.replace("-late"," · delayed input").capitalize(),name+"-base",name,"brother")
    out.append("<p>Mesen redirects an interaction in Katarina’s room into event 852. "
               "These assisted checks compare the tile map, patterns and visible letters.</p>")
    pair("Count Leonid","default-base","default-trial","page14")
    for key,title in (("default","Monika"),("renamed","Three-byte edit"),("custom","Eight-byte edit")):
        pair(title,key+"-base",key+"-trial","page15")
    (r.WORK/"camp-willow-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-willow-",dir=r.WORK))
    parent = maple_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
