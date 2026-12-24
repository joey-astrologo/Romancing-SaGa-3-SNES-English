"""The question about Podorui and the vampire reply in event 852 on Relay."""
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

from . import relay_build, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import camp_advance as hello, cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE,MASKS = 0x2DC3C0,0x2DC440
START,FIRST,STOP = 0x2D64DD,0x2D6684,0x2D669D
SPELLING = bytes.fromhex("e3d9e5aa83")
TEXT = ("Podorui?","Great. First goblins,","now vampires.")


def assemble(resume):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Podorui={resume&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_podorui.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Place code overlaps masks")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        lines = {n:json.loads(v) for n,v in db.execute(
            "SELECT line,en_cells FROM messages WHERE line IN (60958,60962)")}
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        name,at,raw = db.execute("SELECT archive_en,offset,raw FROM slots WHERE category='places' AND slot=11").fetchone()
        check(name+"?"==TEXT[0] and base[at:at+len(raw)]==raw and raw.rstrip(b"P")==SPELLING,"Changed place")
    check(any(a<=CODE and b>=MASKS+320 for a,b in free) and base[CODE:MASKS+320]==b"\xff"*448,
          "New place renderer occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c5058e1") and
          base[FIRST:STOP+1]==rom[0x3C2683:0x3C269D] and
          base[FIRST:FIRST+7]==bytes.fromhex("3b0be9e92b1024"),"Changed speech or hook")
    check(lines=={60958:["*place $0b","?",""],60962:["*newline"," ".join(TEXT[1:]),"*pause","","",""]},
          "Changed Steam text")
    body = bytearray(base[FIRST:FIRST+2]+prev.SKIP*2+base[FIRST+4:FIRST+6])
    draws = set()
    for text,count in zip(TEXT[1:],(7,5)):
        body.append(0x24)
        for data in cartridge.encode_blocks(text,count,batch.FONT):
            draws.add(len(body)+1)
            body.extend(data)
    body.extend(prev.SKIP*6)
    check(len(list(return_check.dispatches(body[10:])))==20,"Changed vampire draw time")
    return bytes(body),draws,name_window.default_masks(TEXT[0],batch.FONT,5)


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or relay_build.build()
    check(audit.get("greeting")==60854 and r.sha(base)==audit["sha256"] and "relay_parent" in audit,"Expected Relay")
    body,draws,masks = script(rom,base,audit)
    place = STOP-len(body)
    growth = FIRST-place
    first = START-growth
    code = assemble(place+2)
    old = hello.assemble(START+5)
    check(base[hello.CODE:hello.CODE+len(old)]==old,"Changed greeting renderer")
    greeting = hello.assemble(first+5)
    check(0<growth<=1245 and base[first:START]==b"\xff"*growth and len(draws)==12,"Bad speech growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    data = base[START:FIRST]+body+base[STOP:prev.END]
    event["copy"] = data.hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    event["greeting"]["actor"] -= growth
    event["podorui"] = dict(lines=[60958,60962],body=body.hex(),growth=growth,
                            resume=place+mb.BUS+2,relative=FIRST-START)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    check(not any(FIRST<p-mb.BUS<=STOP for p in markers),"Unexpected earlier draw")
    bits = {p-growth if START<p-mb.BUS<=FIRST else p for p in markers}
    bits.update(mb.BUS+place+i for i in draws)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+12 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks),(prev.HOOK,bytes.fromhex("5cc0c3ed")),(hello.CODE,greeting),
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
    report["passages"] += 2
    report.update(podorui=[60958,60962],podorui_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["podorui"]
    n = info["growth"]
    check(image[FIRST-n:STOP]==bytes.fromhex(info["body"]),"Changed Podorui speech")
    staged = bytearray(image)
    staged[START:hello.STOP] = image[START-n:hello.STOP-n]
    moved = hello.cursor_map((rom,staged,report,events,*rest))
    old = sorted(v for v in moved["852"].values() if FIRST+mb.BUS<=v<STOP+mb.BUS)
    place = FIRST+mb.BUS-n
    new = [place+i for i in (0,2,5,8)]
    # The Japanese title expansion occupied three WRAM slots after the call.
    new.extend(place+10+i for j,i in enumerate(return_check.dispatches(image[FIRST-n+10:STOP]))
               if j not in (10,11,12))
    check(len(old)==len(new)==21,"Changed title mapping")
    lookup = dict(zip(old,new))
    moved["852"] = {k:v-n if v<FIRST+mb.BUS else lookup.get(v,v) for k,v in moved["852"].items()}
    check(min(moved["852"].values())==START-n+mb.BUS,"Changed entrance")
    return moved


WAITS = dict(mikhail=6729,julian=26049,khalid=23799)


def extra(hero):
    return {**hello.extra(hero),WAITS[hero]-43:"podorui",WAITS[hero]+12:"vampires"}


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
                   RS_PLACE="ED6647" if changed else "ED6684",RS_ACTOR="ED64A3" if changed else "ED64E0")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_podorui_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Relay accessed the Podorui allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Relay run")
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


class Page:
    def __init__(self,reply=True):
        self.lines = TEXT if reply else TEXT[:1]

    def ink(self,line):
        return latin.compose(line,batch.FONT)[0] if line else set()


def positions(parent,trial):
    old,new = hello.cursor_map(parent)["852"],cursor_map(trial)["852"]
    check(old.keys()==new.keys(),"Missing speech boundaries")
    moved = {f"{v:06X}":f"{new[k]:06X}" for k,v in old.items() if v!=new[k]}
    # The field monitor can sample operands between instruction records.
    for p in range(START,FIRST):
        pc = f"{p+mb.BUS:06X}"
        relocated = f"{p+mb.BUS-61:06X}"
        check(moved.setdefault(pc,relocated)==relocated,"Wrong prefix mapping")
    moved["ED6689"] = "ED6650"
    return moved


TITLE = (("7ED56D","D571"),("7ED56F","D571"),("7ED571","D571"))
REPLACEMENT = ("ED6679","ED667E","ED6682")


def verify_field(root,label,parent,trial,mapping):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    for changed,trace in enumerate((before,after)):
        check(trace[tick-64][4]==("ED6647" if changed else "ED6684")
              and trace[tick-55][4]==("ED664F" if changed else "ED6688")
              and trace[tick-20][4]==("ED6651" if changed else "ED668A")
              and [t for t,row in trace.items() if row[4]=="ED669D"]==list(range(tick,tick+22))
              and trace[tick+22][4]=="ED669E" and trace[max(trace)][:2]==field.FINISH[hero],
              "Changed timed wait, advance or destination")
    for t,row in before.items():
        if tick-10<=t<=tick-8:
            i = t-tick+10
            check(row[4:6]==TITLE[i],"Missing original noble title")
            pair = (REPLACEMENT[i],"6A92")
        else:
            pair = (mapping.get(row[4],row[4]),row[5])
        check(after[t]==row[:4]+pair+row[6:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("podorui","vampires"):
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        reply = path.stem=="vampires"
        mc.longer_check.verify_ink(target,dict(line=60962 if reply else 60958,height=3),Page(reply),96,167,9)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(96,167,240,215))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),timed=tick-55,
                newline=tick-20,wait=tick,resume=tick+22)


def verify_names(trace,key,changed):
    # The earlier greeting hook was reassembled with a new saved return.
    normalized = []
    place = []
    for t,k,v in trace:
        if k.startswith("request-") and v.startswith("actor ") and changed:
            v = v.replace("ED64A5","ED64E2").replace("ED64A7","ED64E4")
        elif k.startswith("request-") and v.startswith("place "):
            place.append((t,k,v))
        normalized.append((t,k,v))
    hello.verify_name(normalized,key,True)
    guard.verify_name_log(trace,key,True)
    resume = 0xED6649 if changed else 0xED6686
    expected = []
    def add(t,tag,pc,limit,depth):
        value = f"place {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {SPELLING.hex().upper()}"
        expected.append((t,"request-"+tag,value))
    add(10428,"buffer",0x7ED56D,0xD572,1)
    for i in range(5):
        for _ in range(1 if changed else 15):
            add(10428+i,"bold" if changed else "native",0x7ED56E+i,0xD572,1)
    add(10434,"return",resume,0x6A92,0)
    check(len(place)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(place,expected)),"Wrong Podorui expansion, renderer or return")


def verify_calls(old,new,mapping):
    check(len(old)==len(new),"Changed interpreter record count")
    for a,b in zip(old,new):
        check(len(a)==len(b)==14,"Incomplete interpreter record")
        t = int(a[0])
        row = list(a)
        row[3] = mapping.get(a[3],a[3])
        row[6] = "ED6649" if a[6]=="ED6695" else mapping.get(a[6],a[6])
        if 10481<=t<=10483:
            i = t-10481
            check(tuple(a[3:5])==TITLE[i] and a[5:7]==["01","ED6695"] and
                  a[1]==("pop" if i==2 else "step"),"Changed Japanese title call")
            row[1] = "step"
            row[3:6] = [REPLACEMENT[i],"6A92","00"]
        if 10428<=t<=10605:
            row[12:] = b[12:]  # New text positions are checked on the corresponding screen.
        check(row==b,f"Changed interpreter state at {t}")


def verify_room(root,key,parent,trial,mapping):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories,calls = [],[]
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
        prev.loanne.verify_place(folder,cart,True)
        steps,seen = mc.observe(folder,cart[1],cart[5])
        check([row[:3] for row in steps if 10436<=row[0]<=10471 or 10491<=row[0]<=10602]==[
            (10436,0xED664F if changed else 0xED6688,0x2B),(10471,0xED6651 if changed else 0xED668A,0x24),
            (10491,0xED669D,0x2C),(10602,0xED669E,0x2A)],"Wrong timed stop or input pause")
        if changed:
            check(len({p for p in seen if 0xED6651<p<0xED669D})==12,"Missing vampire draws")
        calls.append([line.split() for line in (folder/"calls.tsv").read_text().splitlines()])
    check(histories[0]==histories[1],"Changed supplies or subsequent events")
    verify_calls(*calls,mapping)
    frame = mc.opening_english.verify_tiles((new/"page13.bin").read_bytes(),Page(),(5,7,5),starts=(2,7,14))
    check(frame==10503,"Stale Podorui capture")
    mc.longer_check.verify_ink(new/"page13.png",dict(line=60962,height=3),Page(),96,167,9)
    for f in old.glob("*.bin"):
        if f.name!="page13.bin":
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(timed=10436,newline=10471,wait=10491,resume=10602,records=len(calls[0]))


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    check((root/"default-base/candidate.tsv").read_bytes()==b"","Relay read new storage")
    mapping = positions(parent,trial)
    check(len(mapping)==445,"Missing Podorui addresses")
    markers = mc.verify_marker_log(root/"markers",trial[5])
    extra_hits = nxt.verify_probe(root/"overflow",trial[5])
    check(extra_hits+markers["english"]==len(trial[5]),"Missing marker coverage")
    gaps = nxt.free_ranges(trial[1],trial[4])
    check([(f"{a:06X}",b-a) for a,b in gaps]==trial[2]["script_gaps"],"Changed script gaps")
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  routes={k:verify_field(root,k,parent,trial,mapping) for k in guard.ROUTES},
                  mesen={k:verify_room(root,k,parent,trial,mapping) for k in guard.CASES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra_hits,pattern=nxt.verify_probe(root/"pattern",nxt.test_bits()))
    (root/"podorui.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>Podorui and the vampires</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>Podorui and the vampires · lines 60958 and 60962</h1><p>Relay on the left, '
           'the new translation on the right. Watch the smaller window at the lower right. '
           'The earlier request stays visible above it. All field pairs receive the same controller inputs '
           'from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    pair("Mikhail · destination during the timed pause","mikhail-base","mikhail","podorui")
    for hero in ("mikhail","julian","khalid"):
        pair(hero.title()+" · full reply",hero+"-base",hero,"vampires")
    out.append("<p>A separate Mesen test redirects an interaction in Katarina’s room. It checks the "
               "same text against the tile data. The last pair uses a temporary name override to check "
               "the earlier greeting after moving the script.</p>")
    pair("Assisted reply","default-base","default-trial","page13")
    pair("Earlier greeting · full eight-byte name","custom-base","custom-trial","page1")
    (r.WORK/"camp-podorui-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-podorui-",dir=r.WORK))
    parent = relay_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
