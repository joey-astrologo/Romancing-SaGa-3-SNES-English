"""Event 852 request to escort Monika to Podorui on Harbor."""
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

from . import harbor_build, camp_podorui as town, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import camp_advance as hello, cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE,MASKS = 0x2F3880,0x2F3940
START,FIRST,STOP = 0x2D64A0,0x2D660F,0x2D663E
SPELLING = bytes.fromhex("e3d9e5aa83")
TEXT = ("Brave adventurers, will you not do me one","more service?",
        "I ask that you escort"," further north to","seek refuge")



def assemble(place,actor):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Place={place&65535}","-D",f"Actor={actor&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_request.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Place code overlaps masks")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=60937").fetchone()[0])
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        for category,slot,label,spelling in (("places",11,"Podorui",SPELLING),
                                              ("characters",6,"Monika",guard.DEFAULT)):
            name,at,raw = db.execute("SELECT archive_en,offset,raw FROM slots WHERE category=? AND slot=?",
                                     (category,slot)).fetchone()
            check(label==name and base[at:at+len(raw)]==raw and raw.rstrip(b"P")==spelling,"Changed name")
    check(any(a<=CODE and b>=MASKS+512 for a,b in free) and base[CODE:MASKS+512]==b"\xff"*704,
          "New request renderer occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5cc0c3ed") and
          base[FIRST:STOP+1]==rom[0x3C264B:0x3C267B],"Changed speech or hook")
    check(en==["*newline",TEXT[0]+" "+TEXT[1],"*pause","*newline",TEXT[2]+" ","*NPCname $06",
               TEXT[3]+" "+TEXT[4]+" in ","*place $0b",".","*pause"]+[""]*7,"Changed Steam text")
    body = bytearray(b"\x24")
    draws = set()
    def row(index,count):
        for data in cartridge.encode_blocks(TEXT[index],count,batch.FONT,limit=14):
            draws.add(len(body)+1)
            body.extend(data)
    row(0,14)
    row(1,5)
    pause = len(body)
    body.extend(b"\x2c\x24")
    row(2,8)
    body.extend(bytes.fromhex("24 4a06"))
    actor = len(body)
    row(3,6)
    body.append(0x24)
    row(4,4)
    body.extend(bytes.fromhex("3b0b"))
    masks = name_window.default_masks(" in Podorui.",batch.FONT,5)+name_window.default_masks("Monika",batch.FONT,3)
    return bytes(body),draws,masks,actor,pause


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or harbor_build.build()
    check(audit.get("podorui")==[60958,60962] and r.sha(base)==audit["sha256"] and "harbor_parent" in audit,"Expected Harbor")
    body,draws,masks,actor,pause = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    code = assemble(STOP,place+actor)
    old = hello.assemble(START+5)
    check(base[hello.CODE:hello.CODE+len(old)]==old,"Changed greeting renderer")
    greeting = hello.assemble(first+5)
    check(0<growth<=1184 and base[first:START]==b"\xff"*growth and len(draws)==37,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"],event["podorui"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    event["greeting"]["actor"] -= growth
    event["escort"] = dict(line=60937,body=body.hex(),growth=growth,actor=place+actor+mb.BUS,
                           pause=place+pause+mb.BUS,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+37 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks),(prev.HOOK,bytes.fromhex("5c8038ef")),(hello.CODE,greeting),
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
    report.update(escort=60937,escort_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["escort"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed request speech")
    staged = bytearray(image)
    staged[START:hello.STOP-61] = image[START-n:hello.STOP-61-n]
    moved = town.cursor_map((rom,staged,report,events,*rest))
    pairs = {0xED660F:0xED6589,0xED6626:0xED65E4,0xED6627:0xED65E5,
             0xED6628:0xED660B,0xED662F:0xED663C}
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6580,julian=25900,khalid=23650)


def extra(hero):
    return {**town.extra(hero),WAITS[hero]+12:"request",WAITS[hero]+72:"following"}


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_continued.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE="ED663C" if changed else "ED662F",RS_ACTOR="ED660B" if changed else "ED6628")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_request_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Harbor accessed the request allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Harbor run")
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



def stream(cart,changed,part,length=3):
    """One expected field sample per video frame, including scroll stalls."""
    from . import windows
    data = cart[1]
    start = (FIRST-134 if changed else FIRST)
    pause = 0x2D65E4 if changed else 0x2D6626
    pc,end = (start,pause) if not part else (pause+1,STOP)
    result = []
    while pc<end:
        code = data[pc]
        pos = (f"{pc+mb.BUS:06X}","6A92")
        result.append(pos)
        if code==0x24:
            result.extend([pos]*2)
            pc += 1
        elif code in (0x4A,0x3B):
            limit = 0xD56D+(length if code==0x4A else 5)
            result.extend((f"7E{i:04X}",f"{limit:04X}") for i in range(0xD56D,limit+1))
            pc += 2
        elif changed:
            check(0x50<=code<=0x5F,"Wrong request marker")
            if pc==0x2D65CE: # The fourteenth block forces a scroll.
                result.extend([pos]*2)
            pc += 1
            while 128<=data[pc]<128+len(batch.FONT):
                pc += 1
        else:
            pc = windows.decode(data,pc,end)[pc].end
    check(pc==end and len(result)==(24 if not part else 31+5*changed+length),"Changed request duration")
    return result


def native_row(path,top,width=224):
    from .grant_check import foreground
    source = foreground(path)
    row = {(x,y) for x in range(width) for y in range(16) if source[(y+top)*256+16+x]}
    check(row,"Missing native row")
    return row


class Page:
    def __init__(self,source,first,top=15,length=0):
        self.lines = (-2,-1,0,1) if first else (1,2,3,4)
        self.rows = {}
        if first:
            self.rows = {-2:native_row(source,top),-1:native_row(source,top+16)}
        if length:
            self.rows[3] = native_row(source,top+16,length*14)
        self.length = length

    def ink(self,line):
        def ink(text,x=0):
            return {(i+x,j) for i,j in latin.compose(text,batch.FONT)[0]}
        if line==3:
            if self.length:
                return self.rows[3] | ink(TEXT[3],48 if self.length==3 else 112)
            return ink("Monika") | ink(TEXT[3],48)
        if line==4:
            return ink(TEXT[4]) | ink(" in Podorui.",64)
        return self.rows[line] if line<0 else ink(TEXT[line])


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        for i,start in enumerate((tick-24,tick+21)):
            sequence = stream(cart,changed,i)
            if changed and i==0 and hero!="mikhail":
                # Snes9x holds the auto-scroll cursor for one extra frame on the two forest routes.
                sequence.insert(17,("ED65CE","6A92"))
            check([trace[t][4:6] for t in range(start,start+len(sequence))]==sequence,
                  "Changed request dispatches "+label)
        check([t for t,row in trace.items() if row[4]==("ED65E4" if changed else "ED6626")]
              ==list(range(tick+int(changed and hero!="mikhail"),tick+21)) and
              [t for t,row in trace.items() if row[4]=="ED663E"]==list(range(tick+55+5*changed,tick+81))
              and trace[tick+81][4]=="ED663F" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed input wait or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-24<=t<tick+81:
            pair = after[t][4:6]  # Both scripts checked above.
        elif START+mb.BUS<=pc<=FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-134:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("request","following","podorui","vampires"):
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        first = path.stem=="request"
        mc.longer_check.verify_ink(target,dict(line=60937,height=4),Page(path,first),16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,47 if first else 15,240,79))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick+int(hero!="mikhail"),tick+60],
                resumes=[tick+21,tick+81])

def verify_names(trace,key,changed):
    guard.verify_name_log(trace,key,True)
    actor = guard.CASES[key].upper() or guard.DEFAULT.hex().upper()
    expected = []
    for kind,name,tick,resume in (
            ("actor",actor,10077 if changed else 10066,0xED660D if changed else 0xED662A),
            ("place",SPELLING.hex().upper(),(10092 if changed else 10074)+len(actor)//2,
             0xED663E if changed else 0xED6631)):
        length = len(name)//2
        end = 0xD56D+length
        bold = changed and (kind=="place" or key=="default")
        def add(t,tag,pc,limit,depth):
            value = f"{kind} {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
            expected.append((t,"request-"+tag,value))
        add(tick,"buffer",0x7ED56D,end,1)
        for i in range(length):
            for _ in range(1 if bold else 15):
                add(tick+i,"bold" if bold else "native",0x7ED56E+i,end,1)
        add(tick+length+1,"return",resume,0x6A92,0)
    seen = [row for row in trace if row[1].startswith("request-")]
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Wrong Monika or Podorui expansion, renderer or return")


def verify_tiles(old,new,length,wait):
    first = Page(old/"page11.png",True,111)
    mc.longer_check.verify_ink(new/"page11.png",dict(line=60937,height=4),first,16,111,14)
    raw = (new/"page11.bin").read_bytes()
    # The two Japanese rows have the original native tile patterns and borders.
    check(raw[:2018]==(old/"page11.bin").read_bytes()[:2018],"Changed retained rows")
    first.lines = (0,1)
    frame = mc.opening_english.verify_tiles(raw[:2]+raw[2018:],first,(14,5),
                                            starts=(57,71),slots=14,height=2)
    check(frame==9963,"Stale question capture")
    second = Page(old/"page12.png",False,111,length)
    mc.longer_check.verify_ink(new/"page12.png",dict(line=60937,height=4),second,16,111,14)
    ids = None
    if length==8:
        # The last native glyph completes the seventh block. The engine allocates
        # one unused slot before the English suffix begins.
        ids = [range(71,76),range(76,84),[*range(84,91),*range(92,98)],range(98,107)]
    frame = mc.opening_english.verify_tiles((new/"page12.bin").read_bytes(),second,
                                            (5,8,13 if ids else 9,9),starts=(71,76,84,93),
                                            slots=14,height=4,tile_ids=ids)
    check(frame==wait+12,"Stale destination capture")


def verify_calls(rows,cart,changed,length):
    wait = 10093+length+5*changed
    expected = []
    for part,start in enumerate((9927,10062)):
        seq = stream(cart,changed,part,length)
        for j,(pc,end) in enumerate(seq):
            if pc=="ED65CE" and changed:
                if seq[j+1:j+2]==[seq[j]]:
                    continue
            elif j and seq[j-1]==seq[j]:
                continue
            tag = "pop" if pc=="7E"+end else "step"
            expected.append((start+j,tag,pc,end))
        expected.append((wait if part else 9951,"step","ED663E" if part else
                         ("ED65E4" if changed else "ED6626"),"6A92"))
    expected.append((10242,"step","ED663F","6A92"))
    actual = [(int(a[0]),a[1],a[3],a[4]) for a in rows if 9927<=int(a[0])<=10242]
    check(actual==expected,"Changed timed dispatches")
    other = []
    for a in rows:
        t = int(a[0])
        if 9927<=t<=10242:
            check(a[2]=="852" and a[9:12]==["40","01","040E"],"Changed request window")
            continue
        row = list(a)
        if not changed and t<9927:
            for i in (3,6):
                addr = int(row[i],16)
                if START+mb.BUS<=addr<FIRST+mb.BUS:
                    row[i] = f"{addr-134:06X}"
        if not changed and 10242<t<10428 and row[6]=="ED6631":
            row[6] = "ED663E"
        other.append(row)
    return other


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
        if changed:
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
            check(len({p for p in seen if 0xED6589<p<0xED663E})==36,"Missing request draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed,length))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    wait = 10098+length
    verify_tiles(old,new,0 if key=="default" else length,wait)
    for f in old.glob("*.bin"):
        if f.name not in ("page11.bin","page12.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[9951,wait],resumes=[10062,10242],records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Harbor read new storage")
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
    (root/"request.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>The escort request</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>The escort request · line 60937</h1><p>Harbor on the left, the trial on the right. '
           'The question scrolls into the upper window beneath two earlier Japanese rows. After the '
           'next pause, the lower window opens with “Podorui?” The field replays use the same controller '
           'inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    pair("Mikhail · first pause","mikhail-base","mikhail","request")
    pair("Mikhail · escort and destination","mikhail-base","mikhail","following")
    pair("Julian · the lower window opens","julian-base","julian","podorui")
    pair("Khalid · both windows","khalid-base","khalid","vampires")
    out.append("<p>In the assisted Mesen comparisons the same request appears in Katarina’s room. "
               "Two temporary name substitutions test the game’s original lettering with custom names.</p>")
    for key,title in (("default","Default Monika"),("renamed","One glyph changed"),("custom","Eight-byte name")):
        pair(title,key+"-base",key+"-trial","page12")
    (r.WORK/"camp-request-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-request-",dir=r.WORK))
    parent = harbor_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
