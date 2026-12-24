"""Monika brings news of the coup and Mikhail asks about her escort."""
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

from . import vale_build, camp_vale as vale, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import camp_advance as hello, cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE,MASKS,TITLE = 0x2DC580,0x2D9E00,0x2DC680
START,FIRST,WAIT,QUESTION,STOP = 0x2D62DC,0x2D6341,0x2D635C,0x2D6383,0x2D638C
TEXT = ("Brother, I come bearing grave news!","Godwin is conspiring to overthrow",
        "you and seize the throne!","And these people are...?")
BLOCKS = (12,12,9,8)
NAMES = ((252,"Brother","552129ed"),(48,"Godwin","cfd984b0ae"),(253,"Baron","21162166"))


def assemble(resumes):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        args = [v for (_,label,_),pc in zip(NAMES,resumes) for v in ("-D",f"{label}Addr={pc&65535}")]
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_brook.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=TITLE-CODE,"Name code overlaps masks")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en,q = [json.loads(db.execute("SELECT en_cells FROM messages WHERE line=?",(i,)).fetchone()[0])
                for i in (60863,60876)]
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        for number,label,raw in NAMES:
            name,at,data = db.execute("SELECT unity_en,offset,raw FROM slots WHERE category='characters' AND slot=?",
                                      (number,)).fetchone()
            check(name==label and base[at:at+8]==data==bytes.fromhex(raw).ljust(8,b"P"),"Changed "+label)
    for first,size in ((CODE,384),(MASKS,512)):
        check(any(a<=first and b>=first+size for a,b in free) and base[first:first+size]==b"\xff"*size,
              "New name renderer occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c009aed") and
          base[FIRST:STOP+1]==rom[0x3C2541:0x3C258D],"Changed speech or hook")
    check(en[:7]==["*NPCname $FC",", I come bearing grave news!","*pause","*newline","*NPCname $30",
                    " is conspiring to overthrow you and seize the throne!","*pause"] and not any(en[7:])
          and TEXT[0]=="Brother"+en[1] and " ".join(TEXT[1:3])=="Godwin"+en[5]
          and q[-3:]==["*newline",TEXT[-1],"*pause"],"Changed Steam text")
    body = bytearray()
    draws = set()
    resumes = []
    def lookup(index):
        body.extend((0x4A,NAMES[index][0]))
        resumes.append(len(body))
    def row(i,skip=0):
        for data in list(cartridge.encode_blocks(TEXT[i],BLOCKS[i],batch.FONT,limit=14))[skip:]:
            draws.add(len(body)+1)
            body.extend(data)
    lookup(0)
    row(0,3)
    body.append(0x24)
    # Keep the two adjacent calls for Godwin and the Japanese title. The
    # title contributes two blocks to the English continuation.
    lookup(1)
    lookup(2)
    row(1,7)
    body.append(0x24)
    row(2)
    pause = len(body)
    body.extend(base[WAIT:QUESTION])
    row(3)
    masks = name_window.default_masks(TEXT[0],batch.FONT,12)[:3*64]+name_window.default_masks(TEXT[1],batch.FONT,12)[:7*64]
    return bytes(body),draws,masks,resumes,pause


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or vale_build.build()
    check(audit.get("vale")==60888 and r.sha(base)==audit["sha256"] and "vale_parent" in audit,"Expected Vale")
    body,draws,masks,resumes,pause = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    returns = [place+i+mb.BUS for i in resumes]
    code = assemble(returns)
    old = hello.assemble(START+5)
    check(base[hello.CODE:hello.CODE+len(old)]==old,"Changed greeting renderer")
    greeting = hello.assemble(first+5)
    check(0<growth<=732 and base[first:START]==b"\xff"*growth and len(draws)==31,"Bad speech growth")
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
    event["brook"] = dict(line=60863,clause=60876,body=body.hex(),growth=growth,resumes=returns,
                          wait=place+pause+mb.BUS,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+31 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks[:512]),(TITLE,masks[512:]),(prev.HOOK,bytes.fromhex("5c80c5ed")),(hello.CODE,greeting),
               (first,data),(mb.BITMAP,normal),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(CODE,code),(MASKS,masks[:512]),(TITLE,masks[512:])]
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
    report.update(brook=60863,brook_clause=60876,brook_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["brook"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed coup speech")
    # Recover the Vale prefix so the previous mapper sees the original
    # greeting and can validate every later translation in this script.
    staged = bytearray(image)
    staged[START:FIRST] = image[START-n:FIRST-n]
    moved = vale.cursor_map((rom,staged,report,events,*rest))
    pairs = {old:new-2 for old,new in zip((0xED6341,0xED634D,0xED634F),info["resumes"])}
    pairs.update({old:new for old,new in zip((0xED6343,0xED634F,0xED6351),info["resumes"])})
    pairs.update({v:v-(WAIT+mb.BUS-info["wait"]) for v in range(WAIT+mb.BUS,QUESTION+mb.BUS+1)})
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6156,julian=25476,khalid=23226)


def extra(hero):
    tick = WAITS[hero]
    return {**vale.extra(hero),tick+16:"news",tick+102:"question"}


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_brook.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE="ED6491",RS_ACTOR=f"{source[3]['852']['greeting']['actor']-2:06X}",
                   RS_CAMP_SINON="ED63E9",
                   RS_BROOK=" ".join(f"{i-2:06X}" for i in source[3]["852"]["brook"]["resumes"])
                            if changed else "ED6341 ED634D ED634F",
                   RS_GODWIN="ED649B",RS_NORTH="ED64E3")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_brook_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Vale accessed the new allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Vale run")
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


# The interpreter consumes one or two bytes per glyph in the name buffer.
CURSORS = ((1,3,4),(1,2,3,4,5),(2,4))
RETURNS = ((0xED6343,0xED634F,0xED6351),(0xED62CD,0xED62FC,0xED62FE))


def stream(cart,changed,question=False):
    from . import windows
    image = cart[1]
    start = QUESTION-30*changed if question else FIRST-118*changed
    end = STOP if question else WAIT-30*changed
    check(image[end]==0x2C,"Changed pause")
    calls = {ret-2-mb.BUS:i for i,ret in enumerate(RETURNS[changed])}
    if changed:
        offsets = []
        pc = start
        for call in sorted(calls):
            if pc<=call<end:
                offsets.extend(pc+i for i in return_check.dispatches(image[pc:call]))
                offsets.append(call)
                pc = call+2
        offsets.extend(pc+i for i in return_check.dispatches(image[pc:end]))
    else:
        offsets = list(windows.decode(image,start,end))
    sequence = []
    for pc in offsets:
        sequence.append((f"{pc+mb.BUS:06X}","6A92"))
        if pc in calls:
            index = calls[pc]
            check(image[pc:pc+2]==bytes([0x4A,NAMES[index][0]]),"Changed lookup")
            seq = CURSORS[index]
            sequence.extend((f"{0x7ED56D+i:06X}",f"{0xD56D+seq[-1]:04X}") for i in (0,*seq))
    check(len(sequence)==(8 if question else 33+changed*8),"Changed duration")
    return sequence


class Page:
    def __init__(self,question=False):
        self.lines = TEXT[3:] if question else TEXT[:3]

    def ink(self,line):
        return latin.compose(line,batch.FONT)[0] if line else set()


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        check([trace[t][4:6] for t in range(tick-33,tick+8*changed)]==stream(cart,changed)
              and [trace[t][4:6] for t in range(tick+86,tick+94)]==stream(cart,changed,True),
              "Changed dialogue dispatches "+label)
        check([t for t,row in trace.items() if row[4]==("ED633E" if changed else "ED635C")]
              ==list(range(tick+8*changed,tick+25))
              and trace[tick+25][4]==("ED633F" if changed else "ED635D")
              and [t for t,row in trace.items() if row[4]=="ED638C"]==list(range(tick+94,tick+115))
              and trace[tick+115][4]=="ED638D" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed input wait or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-33<=t<tick+8 or tick+86<=t<tick+94:
            pair = after[t][4:6]
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-118:06X}",row[5])
        elif WAIT+mb.BUS<=pc<QUESTION+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-30:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("news","question","sinon"):
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        q = path.stem!="news"
        y,h = (63,1) if q else (135,4)
        mc.longer_check.verify_ink(target,dict(line=60876 if q else 60863,height=h),Page(q),16,y,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,y,240,y+16*(1 if q else 3)))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick+8,tick+94],
                resumes=[tick+25,tick+115])


def verify_names(trace,key,changed):
    kinds = ("brother","plot","baron")
    others,seen = [],[]
    for t,k,v in trace:
        if k.startswith("request-") and v.split()[0] in kinds:
            seen.append((t,k,v))
            continue
        if changed and k.startswith("request-") and v.startswith("actor "):
            check(v.split()[4] in ("ED626B","ED626D"),"Wrong greeting return")
            v = v.replace("ED626B","ED62E1").replace("ED626D","ED62E3")
        others.append((t,k,v))
    vale.verify_names(others,key,True)
    expected = []
    for i,kind in enumerate(kinds):
        name = NAMES[i][2].upper()
        seq = CURSORS[i]
        tick = (8147,8161+changed,8168+changed)[i]
        resume = RETURNS[changed][i]
        end = 0xD56D+seq[-1]
        def add(t,tag,pc,limit,depth):
            value = f"{kind} {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
            expected.append((t,"request-"+tag,value))
        add(tick,"buffer",0x7ED56D,end,1)
        for j,offset in enumerate(seq):
            for _ in range(1 if changed else 15):
                add(tick+j,"bold" if changed else "native",0x7ED56D+offset,end,1)
        add(tick+len(seq)+1,"return",resume,0x6A92,0)
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Wrong expansion, renderer or return")


def verify_calls(rows,cart,changed):
    expected = []
    for question,start,wait in ((False,8146,0xED633E if changed else 0xED635C),(True,8623,0xED638C)):
        seq = stream(cart,changed,question)
        expected.extend((start+i,"pop" if pc=="7E"+end else "step",pc,end) for i,(pc,end) in enumerate(seq))
        expected.append((start+len(seq),"step",f"{wait:06X}","6A92"))
    actual,other = [],[]
    for row in rows:
        t = int(row[0])
        if 8146<=t<8262 or 8623<=t<8802:
            actual.append((t,row[1],row[3],row[4]))
            check(row[2]=="852" and row[9:12]==["40" if t>=8623 else "00","01","040E"],"Changed window")
            continue
        row = list(row)
        if not changed:
            for i in (3,6):
                addr = int(row[i],16)
                if START+mb.BUS<=addr<FIRST+mb.BUS:
                    row[i] = f"{addr-118:06X}"
                elif WAIT+mb.BUS<=addr<QUESTION+mb.BUS:
                    row[i] = f"{addr-30:06X}"
                elif i==6 and row[i]=="ED6351":
                    row[i] = "ED62FE"
        # Only cursor column and tile advance differ until the prior window
        # clears. The script PC and window shape must still match.
        if 8262<=t<=8265 or 8802<=t<=8803:
            row = row[:12]
        other.append(row)
    check(actual==expected,"Changed dispatches")
    return other


def verify_tiles(old,new):
    raw = (new/"page2.bin").read_bytes()
    tick = mc.opening_english.verify_tiles(raw,Page(),BLOCKS[:3],slots=14,height=4)
    check(tick==8199,"Stale news capture")
    raw = (new/"page5.bin").read_bytes()
    check(len(raw)==4034 and raw[:-1008]==(old/"page5.bin").read_bytes()[:-1008],"Changed prior rows")
    tick = mc.opening_english.verify_tiles(raw[:2]+raw[-1008:],Page(True),(8,),starts=(28,),slots=14,height=1)
    check(tick==8643,"Stale question capture")
    mc.longer_check.verify_ink(new/"page2.png",dict(line=60863,height=4),Page(),16,119,14)
    mc.longer_check.verify_ink(new/"page5.png",dict(line=60876,height=1),Page(True),16,159,14)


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
            check(len({p for p in seen if 0xED62CB<p<0xED633E or 0xED6365<p<0xED638C})==31,"Missing Brook draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    verify_tiles(old,new)
    for f in old.glob("*.bin"):
        if f.name not in ("page2.bin","page5.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[8187,8631],resumes=[8262,8802],records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Vale read new storage")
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
    (root/"brook.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>Monika brings news of the coup</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>Monika brings news of the coup · line 60863 and the last question of 60876</h1><p>Vale on the left, the new translation on the right. '
           'The warning retains all three name lookups. The question stays visible during the reply. The three rows before it remain in Japanese. '
           'The field comparisons use identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    pair("Monika’s warning","mikhail-base","mikhail","news")
    pair("Mikhail’s question","mikhail-base","mikhail","question")
    pair("The escort from Sinon","mikhail-base","mikhail","sinon")
    pair("Julian’s route","julian-base","julian","news")
    pair("Khalid’s route","khalid-base","khalid","sinon")
    out.append("<p>Mesen redirects an interaction in Katarina’s room into event 852. "
               "These assisted checks also compare the tile map, patterns and visible lettering.</p>")
    pair("Assisted warning","default-base","default-trial","page2")
    pair("Assisted question","default-base","default-trial","page5")
    (r.WORK/"camp-brook-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-brook-",dir=r.WORK))
    parent = vale_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
