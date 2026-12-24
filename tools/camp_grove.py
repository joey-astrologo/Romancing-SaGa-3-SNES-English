"""Mikhail acknowledges the rebellion and thanks Monika."""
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

from . import brook_build, camp_brook as brook, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import camp_advance as hello, cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE = 0x2D9B40
START,FIRST,STOP = 0x2D6266,0x2D6343,0x2D6365
TEXT = ("So the brute has finally given in","to his lust for power.",
        " you risked","your life to warn me of his plot.",
        "I should scold you, but... thank you.",brook.TEXT[-1])
BLOCKS = (11,8,4,11,12,8)


def assemble(resume):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Thanks={resume&65535}","-o","name.o",r.ROOT/"asm/camp_grove.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=64,"Name guard too large")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=60876").fetchone()[0])
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        name,at,data = db.execute("SELECT archive_en,offset,raw FROM slots WHERE category='characters' AND slot=6").fetchone()
        check(name=="Monika" and base[at:at+8]==data==guard.DEFAULT+b"P"*5,"Changed Monika slot")
    check(any(a<=CODE and b>=CODE+64 for a,b in free) and base[CODE:CODE+64]==b"\xff"*64,
          "New name guard occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c80c5ed") and
          base[FIRST:STOP]==rom[0x3C2561:0x3C2583] and base[0x21587B:0x215880]==bytes.fromhex("a57bc970d5"),
          "Changed speech or hook")
    check(en==["So the brute's lust for power has gotten the better of him at last.","*pause","*newline",
               "*NPCname $06",", you put yourself at grave risk to inform me of this treachery.","*pause",
               "*newline","Normally I would chide your foolishness, but...thank you.","*newline",TEXT[-1],"*pause"],
          "Changed Steam text")
    body = bytearray()
    draws = set()
    def row(i):
        for data in cartridge.encode_blocks(TEXT[i],BLOCKS[i],batch.FONT,limit=14):
            draws.add(len(body)+1)
            body.extend(data)
    row(0)
    body.append(0x24)
    row(1)
    first = len(body)
    body.extend(bytes.fromhex("2c24 4a06"))
    actor = len(body)
    body.extend(bytes.fromhex("4e01e8"))
    row(2)
    body.append(0x24)
    row(3)
    second = len(body)
    body.extend(bytes.fromhex("2c24"))
    row(4)
    body.append(0x24)
    return bytes(body),draws,actor,first,second


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or brook_build.build()
    check(audit.get("brook_clause")==60876 and r.sha(base)==audit["sha256"] and "brook_menu_parent" in audit,"Expected Brook")
    body,draws,actor,pause,second = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    code = assemble(place+actor)
    old = hello.assemble(START+5)
    check(base[hello.CODE:hello.CODE+len(old)]==old,"Changed greeting renderer")
    greeting = hello.assemble(first+5)
    check(0<growth<=614 and base[first:START]==b"\xff"*growth and len(draws)==46,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"],event["podorui"],event["escort"],event["north"],event["vale"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    event["greeting"]["actor"] -= growth
    news = event["brook"]
    old_code = brook.assemble(news["resumes"])
    check(base[brook.CODE:brook.CODE+len(old_code)]==old_code,"Changed news renderer")
    news["resumes"] = [pc-growth for pc in news["resumes"]]
    news["wait"] -= growth
    news_code = brook.assemble(news["resumes"])
    previous = news["body"]
    news["body"] = base[START+news["relative"]:FIRST].hex()
    event["grove"] = dict(line=60876,body=body.hex(),growth=growth,actor=place+actor+mb.BUS,
                          pause=place+pause+mb.BUS,second=place+second+mb.BUS,previous=previous,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+46 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(prev.HOOK,bytes.fromhex("5c409bed")),(hello.CODE,greeting),(brook.CODE,news_code),
               (first,data),(mb.BITMAP,normal),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(CODE,code)]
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
    report.update(grove=60876,grove_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["grove"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed speech")
    staged = bytearray(image)
    staged[START:FIRST] = image[START-n:FIRST-n]
    staged[FIRST:STOP] = rom[0x3C2561:0x3C2583]
    before = dict(events)
    event = before["852"] = deepcopy(events["852"])
    news = event["brook"]
    news["resumes"] = [v+n for v in news["resumes"]]
    news["wait"] += n
    news["body"] = info["previous"]
    moved = brook.cursor_map((rom,staged,report,before,*rest))
    pairs = {0xED6343:0xED6343-n,0xED6349:info["pause"],0xED634A:info["pause"]+1,
             0xED6363:info["second"],0xED6364:info["second"]+1}
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6192,julian=25512,khalid=23262)


def extra(hero):
    tick = WAITS[hero]
    shots = brook.extra(hero)
    del shots[tick+66]
    return {**shots,tick+17:"power",tick+47:"risk",tick+77:"question"}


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_grove.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE="ED6491",RS_ACTOR=f"{source[3]['852']['greeting']['actor']-2:06X}",
                   RS_CAMP_SINON="ED63E9",
                   RS_BROOK=" ".join(f"{i-2:06X}" for i in source[3]["852"]["brook"]["resumes"]),
                   RS_GROVE=f"{source[3]['852']['grove']['actor']-2:06X}" if changed else "FFFFFF",
                   RS_GODWIN="ED649B",RS_NORTH="ED64E3")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_grove_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Brook accessed the new allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Brook run")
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


STOPS = ((0xED6343,0xED6349,0xED6363,0xED638C),
         (0xED627A,0xED62D6,0xED6326,0xED638C))


def stream(cart,changed,part,key="default"):
    """Model each source or compiled instruction, live actor, and scroll stall."""
    from . import windows
    data = cart[1]
    start,end = STOPS[changed][part:part+2]
    pc = start-mb.BUS+int(part>0)
    end -= mb.BUS
    check(data[end]==0x2C,"Changed pause")
    result = []
    length = len(guard.CASES[key])//2 or 3
    while pc<end:
        pos = (f"{pc+mb.BUS:06X}","6A92")
        code = data[pc]
        result.append(pos)
        if code==0x24:
            if changed and part==2:
                result.extend([pos,pos])
            pc += 1
        elif changed and code==0x4A:
            check(data[pc+1]==6 and data[pc+2:pc+5]==bytes.fromhex("4e01e8"),"Bad Monika lookup")
            limit = 0xD56D+length
            result.extend((f"7E{i:04X}",f"{limit:04X}") for i in range(0xD56D,limit+1))
            pc += 2 if key=="default" else 4
        elif changed and code in (0x4E,0xE8):
            pc += 3 if code==0x4E else 1
        elif changed or pc>=STOP:
            check(0x50<=code<=0x5F,"Bad English block")
            pc += 1
            while 128<=data[pc]<128+len(batch.FONT):
                pc += 1
        else:
            pc = windows.decode(data,pc,end)[pc].end
    expected = (20,20+length,26) if changed else (6,24,9)
    check(pc==end and len(result)==expected[part],"Changed response duration")
    return result


class Page:
    def __init__(self,part,custom=None,length=0):
        self.lines = ((0,1),(0,1,2,3),(2,3,4,5))[part]
        self.custom = custom
        self.length = length

    def ink(self,line):
        if line=="":
            return set()
        if line==2:
            name = latin.compose("Monika,",batch.FONT)[0] if self.custom is None else self.custom
            offset = {0:48,3:64,8:128}[self.length]
            return name | {(x+offset,y) for x,y in latin.compose(TEXT[2],batch.FONT)[0]}
        return latin.compose(TEXT[line],batch.FONT)[0]


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        for part,(offset,end) in enumerate(((-6,19),(19,49),(49,79))):
            seq = stream(cart,changed,part)
            wait = f"{STOPS[changed][part+1]:06X}"
            check([trace[t][4:6] for t in range(tick+offset,tick+offset+len(seq))]==seq and
                  [t for t,row in trace.items() if row[4]==wait and row[5]=="6A92"]==
                  list(range(tick+offset+len(seq),tick+end)),"Changed response or wait "+label)
        check(trace[tick+79][4]=="ED638D" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed final advance or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-6<=t<tick+79:
            pair = after[t][4:6]
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-201:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    parts = {"power":0,"risk":1,"question":2,"sinon":2}
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in parts:
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        part = parts[path.stem]
        mc.longer_check.verify_ink(target,dict(line=60876,height=4),Page(part),16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            # The last question stays in its original row after both scrolls.
            diff.paste((0,0,0),(16,15,240,(47,79,63)[part]))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick+14,tick+42,tick+75],
                resumes=[tick+19,tick+49,tick+79])


def verify_names(trace,key,changed):
    seen,others = [],[]
    for t,k,v in trace:
        if k.startswith("request-") and v.startswith("grove "):
            seen.append((t,k,v))
            continue
        if changed and k.startswith("request-") and v.split()[0] in ("actor","brother","plot","baron"):
            parts = v.split()
            for i in (1,4):
                if parts[i].startswith("ED"):
                    parts[i] = f"{int(parts[i],16)+201:06X}"
            v = " ".join(parts)
        others.append((t,k,v))
    brook.verify_names(others,key,True)
    expected = []
    if changed:
        name = guard.CASES[key].upper() or guard.DEFAULT.hex().upper()
        length = len(name)//2
        end = 0xD56D+length
        resume = 0xED62DA
        def add(t,tag,pc,limit,depth):
            value = f"grove {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
            expected.append((t,"request-"+tag,value))
        add(8444,"buffer",0x7ED56D,end,1)
        if key!="default":
            resume += 2
        for i in range(length):
            for _ in range(1 if key=="default" else 15):
                add(8444+i,"bold" if key=="default" else "native",0x7ED56E+i,end,1)
        add(8445+length,"return",resume,0x6A92,0)
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Wrong Monika expansion, renderer or return")


def verify_calls(rows,cart,changed,key):
    expected = []
    for part,start in enumerate((8268,8442,8622)):
        seq = stream(cart,changed,part,key)
        for i,(pc,end) in enumerate(seq):
            if i and seq[i]==seq[i-1]:
                continue
            expected.append((start+i,"pop" if pc=="7E"+end else "step",pc,end))
        expected.append((start+len(seq),"step",f"{STOPS[changed][part+1]:06X}","6A92"))
    actual,other = [],[]
    for row in rows:
        t = int(row[0])
        if 8268<=t<8802:
            actual.append((t,row[1],row[3],row[4]))
            check(row[2]=="852" and row[9:12]==["40","01","040E"],"Changed response window")
            continue
        row = list(row)
        if not changed:
            for i in (3,6):
                addr = int(row[i],16)
                if START+mb.BUS<=addr<FIRST+mb.BUS:
                    row[i] = f"{addr-201:06X}"
            if t>=8802 and row[6]=="ED6235":
                row[6] = "ED62DA" if key=="default" else "ED62DC"
        other.append(row)
    check(actual==expected,"Changed dispatches")
    return other


def verify_tiles(folder,key):
    from . import camp_request
    length = len(guard.CASES[key])//2
    extra = {0:0,3:1,8:5}[length]
    custom = camp_request.native_row(folder/"page1.png",111) if length else None
    pages = (((11,8),(2,13),8300),
             ((11,8,7+extra,11),(2,13,21,28+extra),8477+5*(length==8)),
             ((7+extra,11,12,8),(21,28+extra,39+extra,51+extra),8660))
    for i,(counts,starts,tick) in enumerate(pages):
        page = Page(i,custom,length)
        data = (folder/f"page{i+3}.bin").read_bytes()
        frame = mc.opening_english.verify_tiles(data,page,counts,slots=14,height=4,starts=starts)
        check(frame==tick,"Stale response capture")
        mc.longer_check.verify_ink(folder/f"page{i+3}.png",dict(line=60876,height=4),page,16,111,14)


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
        verify_names(trace,key,changed)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        markers = cart[5]
        if 0xED65CB in markers:
            # All other glyphs return within a single frame. The full row scrolls.
            rows = (folder/"windows.tsv").read_text().splitlines()
            scroll = [i for i,line in enumerate(rows) if " glyph ED65CB " in line]
            check(len(scroll)==1 and 0xED65CB in markers and rows[scroll[0]-1:scroll[0]+2]==[
                "9943 852 step ED65CA 55 00 40 01 040E 030D 0E",
                "9943 852 glyph ED65CB 8A 00 40 01 040E 030D 0E",
                "9945 852 return ED65CE 50 00 40 01 040E 0300 00"],"Wrong auto-scroll return")
            markers = markers-{0xED65CB}
        prev.loanne.verify_place(folder,(*cart[:5],markers),True)
        _,seen = mc.observe(folder,cart[1],markers)
        if changed:
            check(len({p for p in seen if 0xED627A<p<0xED638C})==54,"Missing response draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed,key))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    verify_tiles(new,key)
    for f in old.glob("*.bin"):
        if f.name not in ("page3.bin","page4.bin","page5.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[8288,8465+5*(key=="custom"),8648],resumes=[8442,8622,8802],records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Brook read new storage")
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
    (root/"grove.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>Mikhail thanks Monika</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>Mikhail thanks Monika · line 60876</h1><p>Brook on the left, the new translation on the right. '
           'Mikhail’s response now scrolls through all three pauses in English. His question stays visible as Monika introduces the party. '
           'The field comparisons use identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    pair("Mikhail · the rebellion","mikhail-base","mikhail","power")
    pair("Mikhail · Monika’s warning","mikhail-base","mikhail","risk")
    pair("Mikhail · the question","mikhail-base","mikhail","question")
    pair("Mikhail · the escort from Sinon","mikhail-base","mikhail","sinon")
    pair("Julian’s route","julian-base","julian","question")
    pair("Khalid’s route","khalid-base","khalid","sinon")
    out.append("<p>Mesen redirects an interaction in Katarina’s room into event 852. "
               "These assisted checks temporarily change Monika’s name during lookup.</p>")
    pair("One changed glyph","renamed-base","renamed-trial","page4")
    pair("Eight-byte name after the scroll","custom-base","custom-trial","page5")
    (r.WORK/"camp-grove-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-grove-",dir=r.WORK))
    parent = brook_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
