"""The opening address to Monika in the war camp, on Atlas."""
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

from . import atlas_build, batch, camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import cartridge, field_dialogue as field, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, return_check, selector, storage
from .remaster import check

CODE,MASKS = 0x215850,0x21A940
START,STOP = 0x2D651F,0x2D6540
TEXT = "why in the world are you here?"
SPELLING = "Monika,"
PADDING = 13


def assemble(resume):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Greeting={resume&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_advance.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=nxt.CODE-CODE,"Name code overlaps extra dispatcher")
    return code


def script(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute(
            "SELECT ja_cells,en_cells FROM messages WHERE line=60854").fetchone())
        free = storage.runs(rom,storage.reserved(db,rom,audit))
        name,at,raw = db.execute("SELECT archive_en,offset,raw FROM slots WHERE category='characters' AND slot=6").fetchone()
        check(name+","==SPELLING and base[at:at+len(raw)]==raw and raw.rstrip(b"P")==guard.DEFAULT,"Changed name")
    for addr,size in ((CODE,176),(MASKS,192)):
        check(any(a<=addr and b>=addr+size for a,b in free) and base[addr:addr+size]==b"\xff"*size,
              "New name storage occupied")
    check(base[prev.HOOK:prev.HOOK+4]==bytes.fromhex("5c6059e1") and
          base[START:STOP+1]==rom[0x3C251E:0x3C2540] and
          base[START:START+7]==bytes.fromhex("4f1d294a06e824"),"Changed greeting or hook")
    check(en==["*NPCname $06",", "+TEXT,"*pause","","","","",""] and
          ja[:4]==["*NPCname $06",";モニカ","、","*newline"],"Changed Steam text")
    body = bytearray(base[START:START+5]+bytes.fromhex("4e01e824"))
    draws = set()
    for data in cartridge.encode_blocks(TEXT,11,batch.FONT,limit=14):
        draws.add(len(body)+1)
        body.extend(data)
    body.extend(prev.SKIP*PADDING)
    return bytes(body),draws,name_window.default_masks(SPELLING,batch.FONT,3)


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or atlas_build.build()
    check(audit.get("request")==61071 and r.sha(base)==audit["sha256"] and "atlas_parent" in audit,"Expected Atlas")
    body,draws,masks = script(rom,base,audit)
    first = STOP-len(body)
    growth = START-first
    code = assemble(first+5)
    check(0<growth<=1311 and base[first:START]==b"\xff"*growth and len(draws)==11,"Bad greeting growth")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:prev.END],"Changed event copy")
    event["copy"] = (body+base[STOP:prev.END]).hex()
    for item in [*event["passages"],event["place"],*event["challenge"],event["request"]]:
        if "relative" in item:
            check(item["relative"]>=STOP-START,"Unexpected early translation")
            item["relative"] += growth
    event["greeting"] = dict(line=60854,body=body.hex(),growth=growth,actor=first+mb.BUS+5,relative=0)
    report = deepcopy(audit)
    report["events"]["852"] = dict(start=f"{mb.BUS+first:06X}",end="ED6A92",size=prev.END-first)
    updated = [(n,first if n==0x852 else a,b) for n,a,b in rows]
    bits = markers | {mb.BUS+first+i for i in draws}
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+11 and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Wrong marker table")
    planned = [(CODE,code),(MASKS,masks),(prev.HOOK,bytes.fromhex("5c5058e1")),
               (first,body),(mb.BITMAP,normal),(mb.TABLE,selector.encode(updated))]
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
    report.update(greeting=60854,greeting_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in gaps])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    info = events["852"]["greeting"]
    first = START-info["growth"]
    check(image[first:STOP]==bytes.fromhex(info["body"]),"Changed greeting")
    moved = prev.cursor_map(trial)
    positions = sorted(v for v in moved["852"].values() if START+mb.BUS<=v<STOP+mb.BUS)
    target = [first+mb.BUS+i for i in (0,2,3,5)]
    target.extend(first+mb.BUS+8+i for i in return_check.dispatches(image[first+8:STOP]))
    check(len(positions)==len(target)==29,"Changed greeting dispatch count")
    lookup = dict(zip(positions,target))
    moved["852"] = {k:lookup.get(v,v) for k,v in moved["852"].items()}
    check(min(moved["852"].values())==first+mb.BUS,"Changed greeting mapping")
    return moved


WAITS = dict(mikhail=6094,julian=25427,khalid=23177)


def extra(hero):
    return {**prev.extra(hero),WAITS[hero]+12:"greeting"}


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
                   RS_PLACE="ED6879",RS_ACTOR="ED64E0" if changed else "ED6522")
        if watch:
            check(not changed,"Watch the original cartridge only")
            env["RS_WATCH_WINDOWS"] = env["RS_WINDOWS"]
            env["RS_WINDOWS"] = str(r.TEST/"camp_advance_space.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==source[1],"Changed replay image")
    if watch:
        check((folder/"candidate.tsv").read_bytes()==b"" and r.read_trace(folder)[-1]==(16500,"done","7"),
              "Atlas accessed the greeting allocation or did not finish")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Atlas run")
            shutil.copytree(src,root/src.name)
    return verify(root,parent,trial)


class Greeting:
    lines = (SPELLING,TEXT)

    def __init__(self,custom=None):
        self.custom = custom

    def ink(self,line):
        if line=="":
            return set()
        if line==SPELLING and self.custom is not None:
            return self.custom
        return latin.compose(line,batch.FONT)[0]


def field_trace(folder,hero,cart):
    check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong cartridge")
    data = json.loads((folder/"core.json").read_text())
    expected = {str(t):n for t,n in {**field.shots(hero),**extra(hero)}.items()}
    check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected and
          data["state"].keys()==expected.keys() and data["frames"]==max(field.shots(hero))
          and all(v["hero"]==field.HEROES[hero][1] for v in data["state"].values()) and
          {p.stem for p in folder.glob("*.png")}==set(expected.values()),"Wrong route or captures")
    return field.parse(folder,hero)


def verify_field(root,label,parent,trial,mapping):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = WAITS[hero]
    end = tick+(27 if hero=="mikhail" else 14)
    for trace in (before,after):
        check([t for t,row in trace.items() if row[4]=="ED6540"]==list(range(tick,end))
              and trace[end][4]=="ED6541" and trace[max(trace)][:2]==field.FINISH[hero],
              "Wrong greeting wait or destination")
    check({row[4] for row in before.values() if row[4] in mapping}==mapping.keys(),"Missing greeting dispatch")
    for t,row in before.items():
        pc = mapping.get(row[4],row[4])
        check(after[t]==row[:4]+(pc,)+row[5:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem!="greeting":
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
            continue
        mc.longer_check.verify_ink(target,dict(line=60854,height=4),Greeting(),16,15,14)
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing translation")
            diff.paste((0,0,0),(16,15,240,79))
            check(diff.getbbox() is None,"Changed adjacent pixels "+path.name)
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),wait=tick,resume=end)


def positions(parent,trial):
    old,new = prev.cursor_map(parent)["852"],cursor_map(trial)["852"]
    check(old.keys()==new.keys(),"Missing boundary")
    return {f"{v:06X}":f"{new[k]:06X}" for k,v in old.items() if v!=new[k]}


def verify_name(trace,key,changed):
    spelling = guard.CASES[key].upper() or guard.DEFAULT.hex().upper()
    length = len(spelling)//2
    end = 0xD56D+length
    bold = changed and key=="default"
    expected = []
    original = 0xED64E2 if changed else 0xED6524
    resume = original+2 if changed and not bold else original
    def add(t,tag,pc,limit,depth,saved):
        value = f"actor {pc:06X} {limit:04X} {depth:02X} {saved:06X} 6A92 {spelling}"
        expected.append((t,"request-"+tag,value))
    add(7865,"buffer",0x7ED56D,end,1,original)
    for i in range(length):
        for _ in range(1 if bold else 15):
            add(7865+i,"bold" if bold else "native",0x7ED56E+i,end,1,resume)
    add(7866+length,"return",resume,0x6A92,0,resume)
    seen = [(t,k,v) for t,k,v in trace if k.startswith("request-") and v.startswith("actor ")]
    check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
          for a,b in zip(seen,expected)),"Changed greeting name dispatch")


def verify_tiles(old,new,key,wait):
    from .grant_check import foreground
    ink = None
    blocks = 3
    if key!="default":
        white = foreground(old/"page1.png")
        ink = {(x,y) for x in range(224) for y in range(16) if white[(111+y)*256+16+x]}
        blocks = 8 if key=="custom" else 4
        check(ink and max(x for x,y in ink)<16*blocks,"Missing or clipped native name")
    page = Greeting(ink)
    frame = mc.opening_english.verify_tiles((new/"page1.bin").read_bytes(),page,
                                            (blocks,11),slots=14,height=4)
    check(frame==wait+12,"Stale capture")
    mc.longer_check.verify_ink(new/"page1.png",dict(line=60854,height=4),page,16,111,14)


def verify_room(root,key,parent,trial,mapping):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories,calls = [],[]
    length = len(guard.CASES[key])//2 or 3
    wait = 7892+length
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room cartridge")
        expected = {"guard.bin"} | {f"page{i}.bin" for i in range(1,36)}
        check({f.name for f in folder.glob("*.bin")}==expected,"Missing or extra room snapshot")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        histories.append([(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace
                          if not (k.startswith("request-") and v.startswith("actor "))])
        guard.verify_name_log(trace,key,True)
        verify_name(trace,key,changed)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        prev.loanne.verify_place(folder,cart,True)
        steps,seen = mc.observe(folder,cart[1],cart[5])
        check([row[:3] for row in steps if wait<=row[0]<=8032]==[
            (wait,0xED6540,0x2C),(8032,0xED6541,0x28)],"Changed greeting wait")
        if changed:
            check(len({p for p in seen if 0xED64E6<p<0xED6540})==11,"Missing greeting draws")
        calls.append([line.split() for line in (folder/"calls.tsv").read_text().splitlines()])
    check(histories[0]==histories[1],"Changed supplies or subsequent events")
    check(len(calls[0])==len(calls[1]),"Changed interpreter record count")
    addresses = dict(mapping)
    if key!="default":
        addresses["ED6524"] = "ED64E4"
    for a,b in zip(*calls):
        if int(a[0])<=8146:
            # The saved pointer changes on the first glyph of a custom name.
            table = mapping if int(a[0])<=7865 else addresses
            for i in (3,6):
                a[i] = table.get(a[i],a[i])
            check(a[:12]==b[:12],"Changed greeting interpreter state")
        else:
            check(a==b,"Changed later interpreter state")
    verify_tiles(old,new,key,wait)
    for f in old.glob("*.bin"):
        if f.name!="page1.bin":
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(wait=wait,resume=8032,name_bytes=length,records=len(calls[0]))


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    mapping = positions(parent,trial)
    check(len(mapping)==29,"Missing greeting addresses")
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
    (root/"greeting.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>The war camp greeting</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>The war camp greeting · line 60854</h1><p>Atlas on the left, the new translation on '
           'the right. The first speaker addresses Monika by name. The game still looks up that name. '
           'Both games receive identical controller inputs from power-on.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    for hero in ("mikhail","julian","khalid"):
        pair(hero.title(),hero+"-base",hero,"greeting")
    out.append("<p>Mesen redirects a conversation in Katarina’s room. The second and third checks "
               "temporarily change the name during lookup. Edited names retain the original glyphs "
               "and comma. Both versions reach the same pause on the same frame.</p>")
    for key,title in (("default","Default spelling"),("renamed","One letter changed"),
                      ("custom","Full eight-byte name")):
        pair(title,key+"-base",key+"-trial","page1")
    pair("Next speaker · unchanged","default-base","default-trial","page2")
    (r.WORK/"camp-advance-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--watch",action="store_true",help="Watch new address ranges on Atlas")
    args = parser.parse_args()
    if args.watch:
        root = Path(tempfile.mkdtemp(prefix="greeting-watch-",dir=r.WORK))
        print(root,flush=True)
        replay(root,"default-base",atlas_build.build(),False,watch=True)
        return
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-advance-",dir=r.WORK))
    parent = atlas_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
