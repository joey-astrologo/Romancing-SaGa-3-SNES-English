"""Monika thanks the party that escorted her from Sinon."""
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

from . import ridge_build, camp_north as north, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import camp_advance as hello, cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE,MASKS = 0x2D9A00,0x2D9A80
START,FIRST,STOP = 0x2D6326,0x2D63D9,0x2D63F7
TEXT = ("Brave heroes who","risked life and limb to","escort me from Sinon.")
BLOCKS = (6,8,8)
SINON = bytes.fromhex("8d9aae")


def assemble(resume):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Sinon={resume&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_vale.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Place code overlaps masks")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=60888").fetchone()[0])
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        name,at,raw = db.execute("SELECT archive_en,offset,raw FROM slots WHERE category='places' AND slot=10").fetchone()
        check(name=="Sinon" and base[at:at+len(raw)]==raw==SINON+b"P"*7,"Changed Sinon slot")
    check(any(a<=CODE and b>=MASKS+192 for a,b in free) and base[CODE:MASKS+192]==b"\xff"*320,
          "New name renderer occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5cc094ed") and
          base[FIRST:STOP+1]==rom[0x3C258F:0x3C25AE],"Changed speech or hook")
    check(en[:4]==["Brave heroes who risked life and limb to escort me from ","*place $0a",".","*pause"]
          and not any(en[4:]) and " ".join(TEXT)==en[0]+"Sinon.","Changed Steam text")
    body = bytearray()
    draws = set()
    for i,(line,blocks) in enumerate(zip(TEXT,BLOCKS)):
        if i:
            body.append(0x24)
        encoded = list(cartridge.encode_blocks(line,blocks,batch.FONT,limit=9))
        for data in encoded[:blocks-(3 if i==2 else 0)]:
            draws.add(len(body)+1)
            body.extend(data)
    body.extend(bytes.fromhex("3b0a"))
    resume = len(body)
    body.extend(prev.SKIP*4)
    masks = name_window.default_masks(TEXT[-1],batch.FONT,8)[-192:]
    return bytes(body),draws,masks,resume


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or ridge_build.build()
    check(audit.get("north")==60918 and r.sha(base)==audit["sha256"] and "ridge_parent" in audit,"Expected Ridge")
    body,draws,masks,resume = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    code = assemble(place+resume)
    old = hello.assemble(START+5)
    check(base[hello.CODE:hello.CODE+len(old)]==old,"Changed greeting renderer")
    greeting = hello.assemble(first+5)
    check(0<growth<=806 and base[first:START]==b"\xff"*growth and len(draws)==19,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"],event["podorui"],event["escort"],event["north"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    event["greeting"]["actor"] -= growth
    event["vale"] = dict(line=60888,body=body.hex(),growth=growth,place=place+resume+mb.BUS,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+19 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks),(prev.HOOK,bytes.fromhex("5c009aed")),(hello.CODE,greeting),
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
    report.update(vale=60888,vale_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["vale"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed Sinon speech")
    staged = bytearray(image)
    staged[START:FIRST] = image[START-n:FIRST-n]
    moved = north.cursor_map((rom,staged,report,events,*rest))
    pairs = {0xED63D9:0xED63D9-n,0xED63DB:info["place"]-2}
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else pairs.get(v,v) for k,v in moved["852"].items()
                    if not FIRST+mb.BUS<=v<STOP+mb.BUS or v in pairs}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6304,julian=25624,khalid=23374)


def extra(hero):
    return {**north.extra(hero),WAITS[hero]+5:"sinon"}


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_vale.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE="ED6491",RS_ACTOR=f"{source[3]['852']['greeting']['actor']-2:06X}",
                   RS_CAMP_SINON=f"{source[3]['852']['vale']['place']-2:06X}" if changed else "ED63DB",
                   RS_GODWIN="ED649B",RS_NORTH="ED64E3")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_vale_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Ridge accessed the Sinon allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Ridge run")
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




def stream(cart,changed):
    """Dispatches for the complete speech up to the input stop, including the live name."""
    from . import windows
    data = cart[1]
    start = FIRST-74 if changed else FIRST
    place = 0x2D63E9 if changed else 0x2D63DB
    check(data[place:place+2]==bytes.fromhex("3b0a") and data[STOP]==0x2C,"Changed place or pause")
    if changed:
        check(data[place+2:STOP]==prev.SKIP*4,"Wrong Sinon padding")
        offsets = [start+p for p in return_check.dispatches(data[start:place])]
        offsets.extend([place,*range(place+2,STOP,3)])
    else:
        offsets = list(windows.decode(data,start,STOP))
    result = []
    for pc in offsets:
        result.append((f"{pc+mb.BUS:06X}","6A92"))
        if pc==place:
            result.extend((f"7E{i:04X}","D570") for i in range(0xD56D,0xD571))
    check(len(result)==30,"Wrong Sinon duration")
    return result


class Page:
    lines = TEXT

    def ink(self,line):
        return latin.compose(line,batch.FONT)[0]


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    for changed,(cart,trace) in enumerate(((parent,before),(trial,after))):
        check([trace[t][4:6] for t in range(tick-30,tick)]==stream(cart,changed),
              "Changed dialogue dispatches "+label)
        check([t for t,row in trace.items() if row[4]=="ED63F7"]==list(range(tick,tick+27))
              and trace[tick+27][4]=="ED63F8" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed input wait or destination")
    for t,row in before.items():
        pc = int(row[4],16)
        pair = row[4:6]
        if tick-30<=t<tick:
            pair = after[t][4:6]
        elif START+mb.BUS<=pc<FIRST+mb.BUS and row[5]=="6A92":
            pair = (f"{pc-74:06X}",row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem!="sinon":
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        mc.longer_check.verify_ink(target,dict(line=60888,height=3),Page(),96,135,9)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(96,135,240,183))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),wait=tick,resume=tick+27)


def verify_names(trace,key,changed):
    others = []
    sinon = []
    for t,k,v in trace:
        if k.startswith("request-") and v.startswith("sinon "):
            sinon.append((t,k,v))
        else:
            if changed and k.startswith("request-") and v.startswith("actor "):
                check(v.split()[4] in ("ED62E1","ED62E3"),"Wrong greeting return")
                v = v.replace("ED62E1","ED632B").replace("ED62E3","ED632D")
            others.append((t,k,v))
    north.verify_names(others,key,True)
    tick = 9008 if changed else 8989
    resume = 0xED63EB if changed else 0xED63DD
    expected = []
    def add(t,tag,pc,end,depth):
        value = f"sinon {pc:06X} {end:04X} {depth:02X} {resume:06X} 6A92 {SINON.hex().upper()}"
        expected.append((t,"request-"+tag,value))
    add(tick,"buffer",0x7ED56D,0xD570,1)
    for i in range(3):
        for _ in range(1 if changed else 15):
            add(tick+i,"bold" if changed else "native",0x7ED56E+i,0xD570,1)
    add(tick+4,"return",resume,0x6A92,0)
    check(len(sinon)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(sinon,expected)),"Wrong Sinon expansion, renderer or return")


def verify_calls(rows,cart,changed):
    expected = [(8986+i,"pop" if pc=="7E"+end else "step",pc,end)
                for i,(pc,end) in enumerate(stream(cart,changed))]
    expected.extend(((9016,"step","ED63F7","6A92"),(9162,"step","ED63F8","6A92")))
    actual = [(int(a[0]),a[1],a[3],a[4]) for a in rows if 8986<=int(a[0])<=9162]
    check(actual==expected,"Changed Sinon dispatches")
    other = []
    for a in rows:
        t = int(a[0])
        if 8986<=t<9016:
            check(a[2]=="852" and a[9:12]==["00","01","0309"],"Changed Sinon window")
            continue
        row = list(a)
        if not changed and t<8986:
            for i in (3,6):
                addr = int(row[i],16)
                if START+mb.BUS<=addr<FIRST+mb.BUS:
                    row[i] = f"{addr-74:06X}"
        if not changed and t>=9016 and row[6]=="ED63DD":
            row[6] = "ED63EB"
        other.append(row)
    return other


def verify_tiles(folder):
    raw = (folder/"page6.bin").read_bytes()
    tick = mc.opening_english.verify_tiles(raw,Page(),BLOCKS,starts=(2,8,16),slots=9,height=3)
    check(tick==9028,"Stale Sinon capture")
    mc.longer_check.verify_ink(folder/"page6.png",dict(line=60888,height=3),Page(),72,119,9)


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
            check(len({p for p in seen if 0xED638F<p<0xED63E9})==19,"Missing Sinon draws")
        rows = [line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
        records.append(len(rows))
        calls.append(verify_calls(rows,cart,changed))
    check(histories[0]==histories[1] and calls[0]==calls[1],"Changed supplies or surrounding events")
    verify_tiles(new)
    for f in old.glob("*.bin"):
        if f.name!="page6.bin":
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(wait=9016,resume=9162,records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Ridge read new storage")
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
    (root/"vale.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>Monika introduces her escort</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>Monika introduces her escort · line 60888</h1><p>Ridge on the left, the new translation on the right. '
           'The lower window uses the original lookup for Sinon. The earlier question above it is still Japanese. '
           'The field comparisons use identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    for label in guard.ROUTES:
        pair(label.replace("-late"," · delayed input").capitalize(),label+"-base",label,"sinon")
    out.append("<p>Mesen redirects a conversation in Katarina’s room into the same dialogue event. "
               "The check compares the rendered tiles as well as the visible letters.</p>")
    pair("Assisted room replay","default-base","default-trial","page6")
    (r.WORK/"camp-vale-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-vale-",dir=r.WORK))
    parent = ridge_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
