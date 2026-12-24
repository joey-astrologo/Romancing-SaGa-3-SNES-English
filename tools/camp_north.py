"""Mikhail departs for Loanne and asks Monika to stay away."""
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

from . import summit_build, camp_request as escort, camp_podorui as town, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import camp_advance as hello, cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE,MASKS = 0x2D94C0,0x2D9580
START,FIRST,STOP = 0x2D641A,0x2D6544,0x2D6589
TEXT = ("My retinue must make haste","and depart for Loanne.",
        "Godwin will doubtless be waiting","for us with blade drawn.",
        " I do not wish","to drag you into this any further,",
        "and must insist that you stay away","at all costs.")
GODWIN = bytes.fromhex("cfd984b0ae")
LOANNE = bytes.fromhex("ac82e598")


def assemble(place,godwin,actor):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"LoanneAddr={place&65535}","-D",f"GodwinAddr={godwin&65535}","-D",f"Actor={actor&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_north.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Place code overlaps masks")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=60918").fetchone()[0])
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        for category,slot,label,spelling in (("places",8,"Loanne",LOANNE),
                    ("characters",48,"Godwin",GODWIN),("characters",6,"Monika",guard.DEFAULT)):
            name,at,raw = db.execute("SELECT coalesce(archive_en,unity_en),offset,raw FROM slots WHERE category=? AND slot=?",
                                     (category,slot)).fetchone()
            check(label==name and base[at:at+len(raw)]==raw and raw.rstrip(b"P")==spelling,"Changed name")
    check(any(a<=CODE and b>=MASKS+576 for a,b in free) and base[CODE:MASKS+576]==b"\xff"*768,
          "New name renderer occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c8038ef") and
          base[FIRST:STOP]==rom[0x3C2606:0x3C264B] and
          base[0x21587B:0x215880]==bytes.fromhex("a57bc970d5"),"Changed speech or hook")
    expected = ["My retinue must make haste and depart for ","*place $08",". ","*NPCname $30",
                " will doubtless be waiting for us with blade drawn.","*pause","*newline","*NPCname $06",
                ", I do not wish to drag you into this any further, and must insist that you stay away at all costs."]
    check(en[:9]==expected and not any(en[9:]) and " ".join(TEXT[:2])==expected[0]+"Loanne." and
          " ".join(TEXT[2:4])=="Godwin"+expected[4] and ","+" ".join(TEXT[4:])==expected[8],
          "Changed Steam text")
    body = bytearray()
    draws = set()
    def row(index,count,start=0,end=None):
        for data in list(cartridge.encode_blocks(TEXT[index],count,batch.FONT,limit=14))[start:end]:
            draws.add(len(body)+1)
            body.extend(data)
    row(0,10)
    body.append(0x24)
    row(1,8,end=4)
    body.extend(bytes.fromhex("3b08"))
    place = len(body)
    body.extend(prev.SKIP*2)
    first_wait = len(body)
    body.extend(bytes.fromhex("2c24 4a30"))
    godwin = len(body)
    row(2,11,start=5)
    body.append(0x24)
    row(3,8)
    body.extend(bytes.fromhex("24 4a06"))
    actor = len(body)
    body.extend(bytes.fromhex("4e01e8"))
    row(4,5)
    body.append(0x24)
    row(5,11)
    last_wait = len(body)
    body.extend(bytes.fromhex("2c24"))
    row(6,12)
    body.append(0x24)
    row(7,4)
    body.extend(bytes.fromhex("2b0a"))
    masks = name_window.default_masks(TEXT[2],batch.FONT,11)[:5*64]+name_window.default_masks(TEXT[1],batch.FONT,8)[4*64:]
    return bytes(body),draws,masks,place,godwin,actor,first_wait,last_wait


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or summit_build.build()
    check(audit.get("escort")==60937 and r.sha(base)==audit["sha256"] and "summit_parent" in audit,"Expected Summit")
    body,draws,masks,loanne,godwin,actor,pause,last = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    code = assemble(place+loanne,place+godwin,place+actor)
    old = hello.assemble(START+5)
    check(base[hello.CODE:hello.CODE+len(old)]==old,"Changed greeting renderer")
    greeting = hello.assemble(first+5)
    check(0<growth<=1050 and base[first:START]==b"\xff"*growth and len(draws)==60,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"],event["podorui"],event["escort"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    event["greeting"]["actor"] -= growth
    event["north"] = dict(line=60918,body=body.hex(),growth=growth,actor=place+actor+mb.BUS,
                           place=place+loanne+mb.BUS,godwin=place+godwin+mb.BUS,
                          pause=place+pause+mb.BUS,last=place+last+mb.BUS,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+60 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks),(prev.HOOK,bytes.fromhex("5cc094ed")),(hello.CODE,greeting),
               (first,data),(mb.BITMAP,normal),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(CODE,code),(MASKS,masks)]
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
    report.update(north=60918,north_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["north"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed departure speech")
    staged = bytearray(image)
    staged[START:FIRST] = image[START-n:FIRST-n]
    moved = escort.cursor_map((rom,staged,report,events,*rest))
    pairs = {0xED6544:0xED6450,0xED6547:0xED6491,0xED6559:0xED6499,0xED655A:0xED649A,
             0xED655B:0xED649B,0xED657E:0xED6537,0xED657F:0xED6538,0xED6587:0xED6587}
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6445,julian=25765,khalid=23515)


def extra(hero):
    tick = WAITS[hero]
    return {**escort.extra(hero),tick+4:"departure",tick+62:"warning",tick+96:"stay"}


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_north.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE="ED6491" if changed else "ED6547",RS_ACTOR="ED6329" if changed else "ED641D",
                   RS_GODWIN="ED649B" if changed else "ED655B",RS_NORTH="ED64E3" if changed else "FFFFFF")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_north_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Summit accessed the departure allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Summit run")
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
    """Model every draw, scroll, live name and skip between input waits."""
    from . import windows
    data = cart[1]
    start,wait,second = (FIRST-244,0x2D6499,0x2D6537) if changed else (FIRST,0x2D6559,0x2D657E)
    pc,end = ((start,wait),(wait+1,second),(second+1,STOP-2))[part]
    length = len(guard.CASES[key])//2 or 3
    stalled = (0x2D64E2,0x2D64FF,0x2D6538,0x2D6572) if changed else (0x2D656C,0x2D657F)
    result = []
    while pc<end:
        code = data[pc]
        pos = (f"{pc+mb.BUS:06X}","6A92")
        result.append(pos)
        if code==0x24:
            if pc in stalled:
                result.extend([pos]*2)
            pc += 1
        elif code in (0x4A,0x3B):
            size = {0x08:4,0x30:5,0x06:length}[data[pc+1]]
            limit = 0xD56D+size
            result.extend((f"7E{i:04X}",f"{limit:04X}") for i in range(0xD56D,limit+1))
            pc += 4 if changed and data[pc+1]==6 and key!="default" else 2
        elif changed and code==0x4E:
            check(data[pc+1]==1,"Changed skip")
            pc += 3
        elif changed and code==0xE8:
            pc += 1
        elif changed:
            check(0x50<=code<=0x5F,"Wrong departure marker")
            pc += 1
            while 128<=data[pc]<128+len(batch.FONT):
                pc += 1
        else:
            pc = windows.decode(data,pc,end)[pc].end
    expected = (23,48+length,22) if changed else (23,39,10)
    check(pc==end and len(result)==expected[part],"Changed departure duration")
    return result


class Page:
    def __init__(self,stage,custom=None,length=0):
        self.lines = {"departure":(0,1),"warning":(2,3,4,5),"stay":(4,5,6,7),"request":(6,7,8,9)}[stage]
        self.custom = custom
        self.length = length

    def ink(self,line):
        if line=="":
            return set()
        if line==4:
            name = latin.compose("Monika,",batch.FONT)[0] if self.custom is None else self.custom
            offset = {0:48,3:64,8:128}[self.length]
            return name | {(x+offset,y) for x,y in latin.compose(TEXT[4],batch.FONT)[0]}
        return latin.compose(TEXT[line] if line<8 else escort.TEXT[line-8],batch.FONT)[0]


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        for i,start in enumerate((tick-23,tick+6,tick+66)):
            sequence = stream(cart,changed,i)
            check([trace[t][4:6] for t in range(start,start+len(sequence))]==sequence,
                  "Changed dialogue dispatches "+label)
        check([t for t,row in trace.items() if row[4]==("ED6499" if changed else "ED6559")]
              ==list(range(tick,tick+6)) and
              [t for t,row in trace.items() if row[4]==("ED6537" if changed else "ED657E")]
              ==list(range(tick+45+12*changed,tick+66)) and
              [trace[t][4] for t in range(tick+76+12*changed,tick+114)]==
              ["ED6587","ED6588"]+["ED6589"]*(36-12*changed)
              and trace[tick+114][4]=="ED658A" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed input wait or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-23<=t<tick+114:
            pair = after[t][4:6]
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-244:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("departure","warning","stay","request"):
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        mc.longer_check.verify_ink(target,dict(line=60918,height=4),Page(path.stem),16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,15,240,47 if path.stem=="request" else 79))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick,tick+57],
                resumes=[tick+6,tick+66],timed=tick+88,scroll=tick+111)
def verify_names(trace,key,changed):
    guard.verify_name_log(trace,key,True)
    actor = guard.CASES[key].upper() or guard.DEFAULT.hex().upper()
    names = [("actor",actor,7865,0xED632B if changed else 0xED641F),
             ("place",LOANNE.hex().upper(),9539 if changed else 9527,0xED6493 if changed else 0xED6549),
             ("godwin",GODWIN.hex().upper(),9704,0xED649D if changed else 0xED655D)]
    if changed:
        names.append(("north",actor,9729,0xED64E5))
    expected = []
    for kind,name,tick,resume in names:
        length = len(name)//2
        end = 0xD56D+length
        monika = kind in ("actor","north")
        bold = key=="default" if monika else changed
        def add(t,tag,pc,limit,depth):
            value = f"{kind} {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
            expected.append((t,"request-"+tag,value))
        add(tick,"buffer",0x7ED56D,end,1)
        if monika and not bold:
            resume += 2
        for i in range(length):
            for _ in range(1 if bold else 15):
                add(tick+i,"bold" if bold else "native",0x7ED56E+i,end,1)
        add(tick+length+1,"return",resume,0x6A92,0)
    seen = [row for row in trace if row[1].startswith("request-")]
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Wrong expansion, renderer or return")


def verify_calls(rows,cart,changed,key):
    length = len(guard.CASES[key])//2 or 3
    wait = 9750+length if changed else 9741
    expected = []
    for part,start in enumerate((9523,9702,9882)):
        seq = stream(cart,changed,part,key)
        for j,(pc,end) in enumerate(seq):
            if j and seq[j-1]==seq[j]:
                continue
            tag = "pop" if pc=="7E"+end else "step"
            expected.append((start+j,tag,pc,end))
        stops = ((9546,"ED6499" if changed else "ED6559"),
                 (wait,"ED6537" if changed else "ED657E"),(9904 if changed else 9892,"ED6587"))
        tick,pc = stops[part]
        expected.append((tick,"step",pc,"6A92"))
    actual = [(int(a[0]),a[1],a[3],a[4]) for a in rows if 9523<=int(a[0])<9927]
    check(actual==expected,"Changed departure dispatches")
    other = []
    for a in rows:
        t = int(a[0])
        if 9523<=t<9927:
            check(a[2]=="852" and a[9:12]==["40","01","040E"],"Changed departure window")
            continue
        row = list(a)
        if not changed and t<9523:
            for i in (3,6):
                addr = int(row[i],16)
                if START+mb.BUS<=addr<FIRST+mb.BUS:
                    row[i] = f"{addr-244:06X}"
        if not changed and 9927<=t<10077 and row[6]=="ED655D":
            row[6] = "ED64E5" if key=="default" else "ED64E7"
        if t==9927:
            row = row[:12]
        other.append(row)
    return other


def verify_tiles(folder,key):
    length = len(guard.CASES[key])//2
    extra = {0:0,3:1,8:5}[length]
    custom = escort.native_row(folder/"page1.png",111) if length else None
    for index,page,blocks,starts,tick in (
            (9,Page("departure"),(10,8),(2,12),9558),
            (10,Page("warning",custom,length),(11,8,8+extra,11),(20,31,39,47+extra),
             9765+5*(length==8)),
            (11,Page("request"),(12,4,14,5),tuple(i+extra for i in (58,70,74,88)),9963),
            (12,escort.Page(None,False),(5,8,9,9),tuple(i+extra for i in (88,93,101,110)),10113)):
        raw = (folder/f"page{index}.bin").read_bytes()
        frame = mc.opening_english.verify_tiles(raw,page,blocks,starts=starts,slots=14,height=4)
        check(frame==tick,"Stale departure capture")
        mc.longer_check.verify_ink(folder/f"page{index}.png",dict(line=60918,height=4),page,16,111,14)


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories,calls,records = [],[],[]
    length = len(guard.CASES[key])//2 or 3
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
            check(len({p for p in seen if 0xED6450<p<0xED6587})==60,"Missing departure draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed,key))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    wait = 9750+length
    verify_tiles(new,key)
    for f in old.glob("*.bin"):
        if f.name not in ("page9.bin","page10.bin","page11.bin","page12.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[9546,wait],resumes=[9702,9882],timed=9904,scroll=9927,records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Summit read new storage")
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
    (root/"north.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>The departure for Loanne</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>The departure for Loanne · line 60918</h1><p>Summit on the left, the new translation on the right. '
           'The upper window now stays in English while the warning scrolls into the next request. '
           'The field comparisons use identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    for label,title in (("departure","First pause · Loanne"),("warning","Second pause · Godwin and Monika"),
                        ("stay","Timed pause · the rest of the warning"),("request","Next request")):
        pair(title,"mikhail-base","mikhail",label)
    pair("Julian · departure","julian-base","julian","departure")
    pair("Khalid · the full warning","khalid-base","khalid","stay")
    out.append("<p>Mesen redirects a conversation in Katarina’s room. These comparisons temporarily "
               "supply an edited name during lookup. The game draws it with the native lettering.</p>")
    pair("One changed glyph","renamed-base","renamed-trial","page10")
    pair("Eight-byte name","custom-base","custom-trial","page10")
    (r.WORK/"camp-north-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-north-",dir=r.WORK))
    parent = summit_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
