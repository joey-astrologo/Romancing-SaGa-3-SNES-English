"""Mikhail's final warning to Monika before the group prepares to depart."""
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

from . import willow_build, camp_willow as willow, camp_maple as maple, camp_request as escort, batch
from . import camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, regression as r, relocation, selector, storage
from .remaster import check

CODE = 0x2D97C0
START,FIRST,STOP = 0x2D6043,0x2D66E5,0x2D671F
TEXT = ("be careful.","I wouldn't want you coming back","with a thirst for blood.","Go and make your preparations.")
BLOCKS = (4,11,8,11)


def assemble(resume):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Actor={resume&65535}","-o","name.o",r.ROOT/"asm/camp_birch.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=64,"Name guard too large")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=61003").fetchone())
        free = storage.runs(rom,storage.reserved(db,rom,audit),minimum=64)
        name,at,data = db.execute("SELECT unity_en,offset,raw FROM slots WHERE category='characters' AND slot=6").fetchone()
        check(name=="Monika" and base[at:at+8]==data==guard.DEFAULT+b"P"*5,"Changed Monika")
    check(any(a<=CODE and b>=CODE+64 for a,b in free) and base[CODE:CODE+64]==b"\xff"*64,"New guard occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c00c7ed") and
          base[FIRST:STOP+1]==rom[0x3C26E4:0x3C271F],"Changed speech or hook")
    check(ja[1]=="*NPCname $06" and ja.count("*pause")==2 and "十分注意してくれ。" in ja
          and en[4]=="*NPCname $06" and en[5].endswith("a thirst for blood.")
          and en[7]==" Go and make what preparations you must.","Changed Steam text")
    body = bytearray.fromhex("4a06 4e01e8")
    draws = set()
    for i,(line,count) in enumerate(zip(TEXT,BLOCKS)):
        if i==3:
            body.extend(prev.SKIP*4)
            pause = len(body)
            body.append(0x2C)
        if i:
            body.append(0x24)
        for data in cartridge.encode_blocks(line,count,batch.FONT,limit=14):
            draws.add(len(body)+1)
            body.extend(data)
    body.extend(prev.SKIP*3)
    return bytes(body),draws,pause


def shift_names(event,delta):
    maple.shift_names(event,delta)
    event["maple"]["actor"] += delta
    for key in ("count","leonid","actor","pause"):
        event["willow"][key] += delta


def name_code(event):
    return [*maple.name_code(event),(maple.CODE,maple.assemble(event["maple"]["actor"])),
            (willow.CODE,willow.assemble(event["willow"]))]


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or willow_build.build()
    check(audit.get("willow")==60972 and r.sha(base)==audit["sha256"] and "willow_battle_parent" in audit,"Expected Willow")
    body,draws,pause = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    info = dict(line=61003,body=body.hex(),growth=growth,relative=FIRST-START,
                actor=place+2+mb.BUS,pause=place+pause+mb.BUS)
    code = assemble(info["actor"])
    check(growth==132 and base[first:START]==b"\xff"*growth and len(draws)==34,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    for pos,routine in name_code(event):
        check(base[pos:pos+len(routine)]==routine,"Changed earlier name renderer")
    shift_names(event,-growth)
    event["birch"] = info
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+34 and sum(bin(x).count("1") for x in extra)==75,"Wrong marker table")
    spans = [(CODE,code)]
    planned = [*spans,(prev.HOOK,bytes.fromhex("5cc097ed")),*name_code(event),
               (first,data),(mb.BITMAP,normal),(nxt.BITMAP,extra),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans.append((first,image[first:mb.POOLS[1]]))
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
    report["used"][1] += START-mb.POOLS[1]
    report["overflow_used"][1] += mb.POOLS[1]-first
    report["by_bank"]["ED"] += len(draws)
    report["passages"] += 1
    report.update(birch=61003,birch_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["birch"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed departure")
    staged = bytearray(image)
    staged[START:FIRST] = image[START-n:FIRST-n]
    staged[FIRST:STOP] = rom[0x3C26E4:0x3C271E]
    before = dict(events)
    before["852"] = deepcopy(events["852"])
    shift_names(before["852"],n)
    moved = willow.cursor_map((rom,staged,report,before,*rest))
    pairs = {0xED66E5:0xED66E5-n,0xED66EA:info["actor"]-2,0xED66EC:info["actor"],
             0xED670C:info["pause"],0xED670D:info["pause"]+1}
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6912,julian=26232,khalid=23982)


def extra(hero):
    return {**willow.extra(hero),WAITS[hero]+9:"thirst",WAITS[hero]+43:"prepare"}


def capture(root,label,cart,control=False):
    hero = label.split("-")[0]
    field.capture(root/(label+("-base" if control else "")),hero,cart[1],
                  extra=extra(hero),defer=label.endswith("-late"))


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_birch.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE=f"{source[3]['852']['north']['place']-2:06X}",RS_ACTOR=f"{source[3]['852']['greeting']['actor']-2:06X}",
                   RS_CAMP_SINON=f"{source[3]['852']['vale']['place']-2:06X}",
                   RS_CEDAR=f"{source[3]['852']['cedar']['place']-2:06X}",
                   RS_MAPLE=f"{source[3]['852']['maple']['actor']-2:06X}",
                   RS_WILLOW=" ".join(f"{pc:06X}" for pc in willow.lookups(source,True).values()),
                   RS_BIRCH=f"{source[3]['852']['birch']['actor']-2:06X}" if changed else "ED66EA",
                   RS_BROOK=" ".join(f"{i-2:06X}" for i in source[3]["852"]["brook"]["resumes"]),
                   RS_GROVE=f"{source[3]['852']['grove']['actor']-2:06X}",
                   RS_GODWIN=f"{source[3]['852']['north']['godwin']-2:06X}",
                   RS_NORTH=f"{source[3]['852']['north']['actor']-2:06X}")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_birch_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Willow accessed the new allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Willow run")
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
    pause = cart[3]["852"]["birch"]["pause"]-mb.BUS if changed else 0x2D670C
    start = FIRST-(cart[3]["852"]["birch"]["growth"] if changed else 0)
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
            check(slot==6,"Unknown actor")
            calls.append(slot)
            offsets = range(length+1)
            seq.extend((f"{0x7ED56D+i:06X}",f"{0xD56D+offsets[-1]:04X}") for i in offsets)
            pc += 2
            if changed:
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
    check(calls==([] if part else [6]),"Wrong Monika lookup")
    check(pc==end and len(seq)==(15 if part else 32+length),"Changed departure timing")
    return seq


class Page:
    def __init__(self,part,custom=None,length=0):
        self.lines = (0,1,2,3) if part else (0,1,2)
        self.custom = custom
        self.length = length

    def ink(self,line):
        if line=="":
            return set()
        if line==0:
            name = latin.compose("Monika,",batch.FONT)[0] if self.custom is None else self.custom
            offset = {0:48,3:64,8:128}[self.length]
            return name | {(x+offset,y) for x,y in latin.compose(TEXT[0],batch.FONT)[0]}
        return latin.compose(TEXT[line],batch.FONT)[0]


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    info = trial[3]["852"]["birch"]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        first = info["pause"] if changed else 0xED670C
        for part,(offset,end,wait) in enumerate(((-35,19,first),(19,49,0xED671F))):
            seq = stream(cart,changed,part)
            check([trace[t][4:6] for t in range(tick+offset,tick+offset+len(seq))]==seq and
                  [t for t,row in trace.items() if row[4]==f"{wait:06X}" and row[5]=="6A92"]==
                  list(range(tick+offset+len(seq),tick+end)),"Changed speech or wait "+label)
        check(trace[tick+49][4]=="ED6720" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed final advance or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-35<=t<tick+49:
            pair = after[t][4:6]
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-info['growth']:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("thirst","prepare"):
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        part = path.stem=="prepare"
        mc.longer_check.verify_ink(target,dict(line=61003,height=4),Page(part),16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,15,240,79 if part else 63))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick,tick+34],resumes=[tick+19,tick+49])


def verify_names(trace,key,changed,cart,parent):
    seen,others = [],[]
    for t,k,v in trace:
        if k.startswith("request-"):
            parts = v.split()
            if parts[0]=="birch":
                seen.append((t,k,v))
                continue
            if changed:
                for i in (1,4):
                    if parts[i].startswith("ED"):
                        parts[i] = f"{int(parts[i],16)+cart[3]['852']['birch']['growth']:06X}"
                v = " ".join(parts)
        others.append((t,k,v))
    willow.verify_names(others,key,True,parent)
    expected = []
    name = (guard.CASES[key] or guard.DEFAULT.hex()).upper()
    length = len(name)//2
    end = 0xD56D+length
    tick = 11330 if changed else 11335
    resume = cart[3]["852"]["birch"]["actor"] if changed else 0xED66EC
    bold = changed and key=="default"
    def add(t,tag,pc,limit,depth):
        value = f"birch {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
        expected.append((t,"request-"+tag,value))
    add(tick,"buffer",0x7ED56D,end,1)
    if changed and not bold:
        resume += 2
    for i in range(length):
        for _ in range(1 if bold else 15):
            add(tick+i,"bold" if bold else "native",0x7ED56E+i,end,1)
    add(tick+1+length,"return",resume,0x6A92,0)
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Wrong departure name or return")


def verify_calls(rows,cart,changed,key):
    expected = []
    info = cart[3]["852"].get("birch")
    for part,start in enumerate((11329,11502)):
        seq = stream(cart,changed,part,key)
        expected.extend((start+i,"pop" if pc=="7E"+end else "step",pc,end)
                        for i,(pc,end) in enumerate(seq))
        stop = 0xED671F if part else info["pause"] if changed else 0xED670C
        expected.append((start+len(seq),"step",f"{stop:06X}","6A92"))
    expected.append((11682,"step","ED6720","6A92"))
    actual,other = [],[]
    for row in rows:
        t = int(row[0])
        if t in (11364+5*(key=="custom"),11502):
            check(row[12:]==["0208","0E"],"Wrong third row")
        if t in (11517,11682):
            check(row[12:]==(["030B","0E"] if changed else ["030D","04"]),"Wrong last row")
        if 11329<=t<=11682:
            actual.append((t,row[1],row[3],row[4]))
            check(row[2]=="852" and row[9:12]==["40","01","040E"],"Changed departure window")
            continue
        row = list(row)
        if changed:
            for i in (3,6):
                addr = int(row[i],16)
                if START-info["growth"]+mb.BUS<=addr<FIRST-info["growth"]+mb.BUS:
                    row[i] = f"{addr+info['growth']:06X}"
            if t>11682 and int(row[6],16)==info["actor"]+2*(key!="default"):
                row[6] = "ED66EC"
        other.append(row)
    check(actual==expected,"Changed departure dispatches")
    return other


def verify_tiles(folder,key):
    length = len(guard.CASES[key])//2
    extra = {0:0,3:1,8:5}[length]
    custom = escort.native_row(folder/"page1.png",111) if length else None
    for i,tick in enumerate((11376+5*(length==8),11529)):
        page = Page(i,custom,length)
        data = (folder/f"page{i+17}.bin").read_bytes()
        counts = (7+extra,11,8,11)[:3+i]
        frame = mc.opening_english.verify_tiles(data,page,counts,slots=14,height=4,starts=(2,9+extra,20+extra,28+extra))
        check(frame==tick,"Stale departure capture")
        mc.longer_check.verify_ink(folder/f"page{i+17}.png",dict(line=61003,height=4),page,16,111,14)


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
        verify_names(trace,key,changed,cart,parent)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        markers = cart[5]
        cursor = 0xED6543-(cart[3]["852"]["birch"]["growth"] if changed else 0)
        _,seen = mc.observe(folder,cart[1],markers,escort_scroll=True,escort_cursor=cursor)
        prev.loanne.verify_place(folder,(*cart[:5],markers-{cursor}),True)
        if changed:
            check(len({p for p in seen if 0xED6661<p<0xED671F})==34,"Missing departure draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed,key))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    verify_tiles(new,key)
    for f in old.glob("*.bin"):
        if f.name not in ("page17.bin","page18.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[11364+5*(key=="custom"),11517],resumes=[11502,11682],records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Willow read new storage")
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
    (root/"birch.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    from base64 import b64encode
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Mikhail warns Monika</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Mikhail warns Monika</h1><p>War camp · line 61003</p><p>'
           'Monika’s name now opens the warning. The two original pauses remain in place. '
           'The field comparisons use identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,label in (("Willow",a),("Birch",b)):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            data = b64encode(path.read_bytes()).decode()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{data}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    for name in guard.ROUTES:
        pair(name.replace("-late"," · delayed input").capitalize(),name+"-base",name,"prepare")
    out.append("<p>Mesen redirects an interaction in Katarina’s room into event 852. "
               "These assisted checks compare the tile map, patterns and visible letters.</p>")
    pair("Mikhail’s warning","default-base","default-trial","page17")
    for key,title in (("default","Monika"),("renamed","Three-byte edit"),("custom","Eight-byte edit")):
        pair(title,key+"-base",key+"-trial","page18")
    (r.WORK/"camp-birch-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-birch-",dir=r.WORK))
    parent = willow_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
