"""The three-part request in the war camp, between Khalid's replies."""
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

from . import batch, camp_guard as guard, camp_loanne as loanne, camp_next as nxt, camp_trial as camp
from . import cartridge, field_build, field_dialogue as field, latest, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, selector, storage
from .remaster import check

CODE,MASKS,HOOK = 0x215960,0x215C00,0x3A5B00
START,FIRST,STOP,END = 0x2D65B8,0x2D689A,0x2D68D6,0x2D6A92
TEXT = ("How serendipitous!","I ask you stay behind","and accompany me to",
        "The four of you should be sufficient","escort for")
SKIP = bytes.fromhex("4e0150")


def assemble(place,actor):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Place={place&65535}","-D",f"Actor={actor&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_continued.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=0xA0,"Continued camp code overlaps bitmap")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute(
            "SELECT ja_cells,en_cells FROM messages WHERE line=61071").fetchone())
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        for key,n,text,spelling in (("places",8,"Loanne",loanne.SPELLING),
                                    ("characters",6,"Monika",guard.DEFAULT)):
            name,at,raw = db.execute("SELECT archive_en,offset,raw FROM slots WHERE category=? AND slot=?",
                                     (key,n)).fetchone()
            check(name==text and base[at:at+len(raw)]==raw and raw.rstrip(b"P")==spelling,"Changed name")
    for addr,size in ((CODE,160),(MASKS,448)):
        check(any(a<=addr and b>=addr+size for a,b in free) and base[addr:addr+size]==b"\xff"*size,
              "New name storage occupied")
    check(base[HOOK:HOOK+4]==bytes.fromhex("5c005ee1") and
          base[FIRST-3:STOP+1]==rom[0x3C2798:0x3C27D8],"Changed camp speech or hook")
    check(en==[TEXT[0],"*pause","*newline"," ".join(TEXT[1:3])+" ","*place $08",".","*pause",
               "*newline"," ".join(TEXT[3:])+" ","*NPCname $06",".","*pause","","","",""] and
          ja.count("*pause")==3,"Changed Steam text")
    draws = set()
    body = bytearray()
    def print_row(s,count):
        for data in cartridge.encode_blocks(s,count,batch.FONT,limit=14):
            draws.add(len(body)+1)
            body.extend(data)
    print_row(TEXT[0],7)
    body.extend(SKIP*6+b"\x2c\x24")
    print_row(TEXT[1],8)
    body.append(0x24)
    print_row(TEXT[2],7)
    body.extend(loanne.PLACE)
    place = len(body)
    body.extend(SKIP*3+b"\x2c\x24")
    print_row(TEXT[3],12)
    body.append(0x24)
    print_row(TEXT[4],4)
    body.extend(guard.COMMAND)
    actor = len(body)
    body.append(0xE7)
    masks = name_window.default_masks(" Loanne.",batch.FONT,4)+name_window.default_masks("Monika.",batch.FONT,3)
    start = STOP-len(body)
    return bytes(body),draws,masks,start+place,start+actor


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or field_build.build()
    check(audit.get("challenge")==[61038,61059] and r.sha(base)==audit["sha256"],"Expected Field")
    body,draws,masks,place,actor = script(rom,base,audit)
    code = assemble(place,actor)
    growth = len(body)-(STOP-FIRST)
    first = START-growth
    check(0<growth<=1464 and base[first:START]==b"\xff"*growth and len(draws)==38,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"]]:
        if "relative" in item and item["relative"]>=STOP-START:
            item["relative"] += growth
    event["request"] = dict(line=61071,body=body.hex(),growth=growth,
                            place=place+mb.BUS,actor=actor+mb.BUS,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=len(data))
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<addr-mb.BUS<=STOP for addr in markers),"Unexpected marker")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+FIRST-growth+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+38 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks),(HOOK,bytes.fromhex("5c6059e1")),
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
    report.update(request=61071,request_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def extra(hero):
    first = camp.PAUSE[hero]-171
    return {**nxt.extra(hero),first+7:"surprise",first+37:"travel",first+67:"escort"}


def capture(root,key,cart,control=False):
    hero = key.split("-")[0]
    field.capture(root/(key+("-base" if control else "")),hero,cart[1],extra=extra(hero),
                  defer=key.endswith("-late"))


def cursor_map(trial):
    """Map unchanged boundaries plus the corresponding pauses and live calls."""
    rom,image,report,events,*rest = trial
    request = events["852"]["request"]
    n = request["growth"]
    check(n==153 and image[FIRST-n:STOP]==bytes.fromhex(request["body"]),"Changed camp span")
    old = deepcopy(report)
    old["events"]["852"]["start"] = f"{START+mb.BUS:06X}"
    result = nxt.cursor_map((rom,image,old,events,*rest))
    controls = {0xED689A:0xED6801,0xED68A9:0xED6832,0xED68AA:0xED6833,
                0xED68B8:0xED6879,0xED68C0:0xED6884,0xED68C1:0xED6885,0xED68C2:0xED68D3}
    result["852"] = {a:(v-n if v<FIRST+mb.BUS else controls.get(v,v)) for a,v in result["852"].items()
                     if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in controls}
    check(min(result["852"].values())==START-n+mb.BUS and
          max(result["852"].values())==END+mb.BUS,"Wrong camp map")
    return result


def replay(root,key,source,changed):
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
                   RS_PLACE="ED6879" if changed else "ED68B8",RS_ACTOR="ED68D3" if changed else "ED68C2")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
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
            jobs.extend(pool.submit(replay,root,key+("-trial" if changed else "-base"),data,changed)
                        for data,changed in carts)
        for job in jobs:
            job.result()
    nxt.probes(root,trial)
    if controls:
        import shutil
        for label in (*guard.ROUTES,*guard.CASES):
            src = Path(controls)/(label+"-base")
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Field run")
            shutil.copytree(src,root/src.name)
    return verify(root,parent,trial)


class RequestPage:
    def __init__(self,part,custom=None):
        self.lines = ((0,), (0,1,2), (1,2,3,4))[part]
        self.custom = custom

    def ink(self,line):
        from . import latin
        if line=="":
            return set()
        ink = latin.compose(TEXT[line],batch.FONT)[0]
        if line==2:
            ink |= {(112+x,y) for x,y in latin.compose(" Loanne.",batch.FONT)[0]}
        if line==4:
            if self.custom is not None:
                ink |= self.custom
            else:
                ink |= {(64+x,y) for x,y in latin.compose("Monika.",batch.FONT)[0]}
        return ink


def field_trace(folder,hero,cart):
    check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong cartridge")
    data = json.loads((folder/"core.json").read_text())
    expected = {str(t):n for t,n in {**field.shots(hero),**extra(hero)}.items()}
    check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected and
          data["state"].keys()==expected.keys() and data["frames"]==max(field.shots(hero))
          and all(v["hero"]==field.HEROES[hero][1] for v in data["state"].values()) and
          {p.stem for p in folder.glob("*.png")}==set(expected.values()),"Wrong route or captures")
    return field.parse(folder,hero)


def field_sequence(cart,changed):
    """Build the expected sequence from actual opcodes, including the scroll stall."""
    from . import windows
    image = cart[1]
    pc = FIRST-153 if changed else FIRST
    pauses = (8,4)
    result = []
    while pc<STOP:
        code = image[pc]
        result.append((f"{mb.BUS+pc:06X}","6A92"))
        if code==0x2C:
            result.extend([result[-1]]*(pauses[0]-1))
            pauses = pauses[1:]
            pc += 1
        elif code==0x24:
            if pc==(0x2D68C1 if changed else 0x2D68CB):
                result.extend([result[-1]]*2)
            pc += 1
        elif code in (0x3B,0x4A):
            end = 0xD571 if code==0x3B else 0xD570
            result.extend((f"7E{i:04X}",f"{end:04X}") for i in range(0xD56D,end+1))
            pc += 3 if changed and code==0x4A else 2
        elif changed and image[pc:pc+3]==SKIP:
            pc += 3
        elif changed:
            check(0x50<=code<=0x5f,"Invalid marker")
            pc += 1
            while 128<=image[pc]<128+len(batch.FONT):
                pc += 1
        else:
            pc = windows.decode(image,pc,STOP)[pc].end
    result.extend([("ED68D6","6A92")]*(5 if changed else 8))
    check(len(result)==81 and not pauses and pc==STOP,"Invalid speech timing")
    return result


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = camp.PAUSE[hero]-171
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        expected = field_sequence(cart,changed)
        check([trace[t][4:6] for t in range(tick-13,tick+68)]==expected and
              trace[tick+68][4]=="ED68D7" and trace[max(trace)][:2]==field.FINISH[hero],
              "Wrong request dispatches "+label)
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-13<=t<tick+68:
            pair = after[t][4:6]  # Both instruction streams independently checked above.
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-153:06X}","6A92")
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    parts = {"surprise":0,"travel":1,"escort":2,"61089":2}
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in parts:
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        page = RequestPage(parts[path.stem])
        mc.longer_check.verify_ink(target,dict(line=61071,height=4),page,16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,15,240,79))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),waits=[tick,tick+34,tick+63],
                resumes=[tick+8,tick+38,tick+68])


def verify_tiles(folder,custom=None,wait=12787,blocks=7):
    for part,(number,counts,starts,tick) in enumerate((
            (22,(7,),(0,),12422),(23,(7,8,11),(0,7,15),12608),
            (24,(8,11,12,blocks),(7,15,26,38),wait))):
        page = RequestPage(part,custom)
        frame = mc.opening_english.verify_tiles((folder/f"page{number}.bin").read_bytes(),page,
                                               counts,slots=14,height=4,starts=starts)
        check(frame==tick+12,"Stale capture")
        mc.longer_check.verify_ink(folder/f"page{number}.png",dict(line=61071,height=4),page,16,111,14)


def verify_expansion(trace,key,changed):
    actual = [row for row in trace if row[1].startswith("request-")]
    expected = []
    actor = guard.CASES[key].upper() or "A49787"
    for kind,text,tick,ret in (("place","AC82E598",12600 if changed else 12597,0xED687B if changed else 0xED68BA),
                               ("actor",actor,12783 if changed else 12764,0xED68D5 if changed else 0xED68C4)):
        bold = bool(changed and (kind=="place" or key=="default"))
        length = len(text)//2
        end = 0xD56D+length
        def row(t,tag,pc,limit,depth):
            value = f"{kind} {pc:06X} {limit:04X} {depth:02X} {ret:06X} 6A92 {text}"
            expected.append((t,"request-"+tag,value))
        row(tick,"buffer",0x7ED56D,end,1)
        for j in range(length):
            if bold and kind=="actor" and j==2:
                ret += 1  # The last Monika block already contains the period.
            for _ in range(1 if bold else 15):
                row(tick+j,"bold" if bold else "native",0x7ED56E+j,end,1)
        row(tick+length+1,"return",ret,0x6A92,0)
    check(len(actual)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(actual,expected)),"Changed expansion, spelling or return address")


def custom_ink(folder,length):
    from .grant_check import foreground
    source = foreground(folder/"page24.png")
    # The input name occupies the third row after the original scroll.
    # The final Japanese period is still the eighth glyph in the fourth row.
    name = {(62+x,y) for x in range(14*length) for y in range(16) if source[(143+y)*256+16+x]}
    dot = {(62+14*length+x,y) for x in range(14) for y in range(16) if source[(159+y)*256+16+98+x]}
    check(len(dot)==8 and name,"Missing native glyph reference")
    return name | dot


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories = []
    length = len(guard.CASES[key])//2 or 3
    wait = 12787 if key=="default" else 12785+length
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room cartridge")
        expected = {"guard.bin"} | {f"page{i}.bin" for i in range(1,36)}
        check({f.name for f in folder.glob("*.bin")}==expected,"Missing or extra room snapshot")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        histories.append([(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace
                          if not k.startswith("request-")])
        guard.verify_name_log(trace,key,True)
        verify_expansion(trace,key,changed)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        loanne.verify_place(folder,cart,True)
        steps,seen = mc.observe(folder,cart[1],cart[5])
        waits = [(s[0],s[1]) for s in steps if 12410<=s[0]<=12942 and s[2]==0x2C]
        check(waits==[(12422,0xED6832 if changed else 0xED68A9),
                      (12608,0xED6884 if changed else 0xED68C0),
                      (wait if changed else 12781+length,0xED68D6)],"Changed input waits")
        check([(s[0],s[2]) for s in steps if s[0] in (12582,12762,12942)]
              ==[(12582,0x24),(12762,0x24),(12942,0x3C)],"Changed input advance")
        if changed:
            check(len({p for p in seen if 0xED6801<p<0xED68D6})==38,"Missing request draws")
            if key=="default":
                verify_tiles(folder)
            else:
                verify_tiles(folder,custom_ink(old,length),wait,12 if length==8 else 8)
    check(histories[0]==histories[1],"Changed supplies or later events")
    for f in old.glob("*.bin"):
        if f.name not in ("page22.bin","page23.bin","page24.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(waits=[12422,12608,wait],resume=[12582,12762,12942],name_bytes=length)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    cursor_map(trial)
    markers = mc.verify_marker_log(root/"markers",trial[5])
    extra_hits = nxt.verify_probe(root/"overflow",trial[5])
    check(extra_hits+markers["english"]==len(trial[5]),"Missing marker coverage")
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  routes={k:verify_field(root,k,parent,trial) for k in guard.ROUTES},
                  mesen={k:verify_room(root,k,parent,trial) for k in guard.CASES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra_hits,pattern=nxt.verify_probe(root/"pattern",nxt.test_bits()))
    (root/"request.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>The escort to Loanne</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>The escort to Loanne · line 61071</h1><p>Field on the left, the trial on the right. '
           'The first three panels show successive pauses during Mikhail’s request. The top row scrolls '
           'away to fit the last sentence. Both games receive identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    for title,key in (("First pause","surprise"),("Destination","travel"),
                      ("Escort","escort"),("Reply in the other window","61089")):
        pair(title,"mikhail-base","mikhail",key)
    for hero in ("julian","khalid"):
        pair(hero.title()+" · after the forest",hero+"-base",hero,"escort")
    out.append("<h2>Assisted name checks in Mesen</h2><p>A redirected interaction places the same "
               "speech lower on screen. The last two checks temporarily substitute a name during lookup. "
               "Edited names retain the game’s native glyphs and punctuation.</p>")
    for key,title in (("default","Default spelling"),("renamed","One letter changed"),
                      ("custom","Full eight-byte name")):
        pair(title,key+"-base",key+"-trial","page24")
    (r.WORK/"camp-continued-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-continued-",dir=r.WORK))
    parent = field_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
