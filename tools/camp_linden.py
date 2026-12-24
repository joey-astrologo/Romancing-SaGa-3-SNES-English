"""Mikhail's supplies and equipment advice in the nested 852 to 853 call."""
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

from . import aspen_build, batch, camp_aspen as aspen, camp_birch as birch, camp_willow as willow
from . import camp_continued as prev, camp_guard as guard, camp_next as nxt
from . import cartridge, field_dialogue as field, latest, multibank as mb
from . import multibank_check as mc, regression as r, relocation, return_check, selector, windows
from .remaster import check

START,FIRST,STOP,END,LAST = 0x2F7414,0x2F745A,0x2F747C,0x2F761D,0x2F7F4B
SOURCE = 0x3C28B6
TEXT = ("I've left you some gear.","Equip what you need.")
BLOCKS = (8,7)
GROWTH = 72
NAME,RESUME,WAIT = 0xEF7487,0xEF7489,0xEF74EB


def script(rom,base):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=61177").fetchone())
    check(ja==["使えそうな物を","*newline","持ち物に入れておいた装備してみるといい","*pause",""] and
          en==["I've left any items we could spare in your inventory. ","*pause","*newline",
               "Look through them and equip what you think you'll need.","*pause"],"Changed source text")
    check(base[FIRST:STOP+3]==rom[SOURCE:SOURCE+STOP-FIRST+3] and base[STOP:STOP+3]==bytes.fromhex("2c4f40"),
          "Changed supply scene")
    body = b"\x24".join(b"".join(cartridge.encode_blocks(row,n,batch.FONT)) for row,n in zip(TEXT,BLOCKS))
    body += prev.SKIP*11
    check(len(windows.decode(base,FIRST,STOP))==len(list(return_check.dispatches(body)))==27,"Wrong duration")
    return body


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or aspen_build.build()
    check(audit.get("birch")==61003 and "aspen_battle_parent" in audit and r.sha(base)==audit["sha256"],
          "Expected Aspen")
    body = script(rom,base)
    growth = len(body)-(STOP-FIRST)
    check(growth==GROWTH<=181 and (0x853,START,END) in rows and LAST==mb.POOLS[2]+audit["used"][2] and
          base[LAST:LAST+growth]==b"\xff"*growth,"Occupied EF extension")
    code = guard.assemble(RESUME+growth,END+growth)
    check(len(code)==109 and base[guard.CODE:guard.CODE+109]==guard.assemble(RESUME,END),
          "Changed nested name code")
    events = dict(original)
    event = events["853"] = deepcopy(original["853"])
    check(bytes.fromhex(event["copy"])==base[START:END],"Changed 853")
    event["copy"] = (base[START:FIRST]+body+base[STOP:END]).hex()
    live = event["live"]
    check(live["resume"]==f"{RESUME:06X}" and live["relative"]==guard.FIRST-START,"Changed live name")
    live.update(relative=live["relative"]+growth,resume=f"{RESUME+growth:06X}")
    for item in event["passages"]:
        if "payload" in item:
            check(START+item["relative"]>=STOP,"Overlapping translation")
            item["relative"] += growth
    event["supplies"] = dict(line=61177,relative=FIRST-START,body=body.hex(),growth=growth)
    report = deepcopy(audit)
    shifted,updated = [],[]
    for n,a,b in rows:
        key = f"{n:03X}"
        if n==0x853:
            b += growth
        elif END<=a<LAST:
            check(b<=LAST,"Overlapping event")
            a,b = a+growth,b+growth
            shifted.append(key)
        updated.append((n,a,b))
        report["events"][key] = dict(start=f"{mb.BUS+a:06X}",end=f"{mb.BUS+b:06X}",size=b-a)
    check(len(shifted)==9 and not any(FIRST<p-mb.BUS<=STOP for p in markers),"Bad EF layout")
    bits = {p+growth if STOP<p-mb.BUS<=LAST else p for p in markers}
    bits.update(FIRST+mb.BUS+i+1 for i in return_check.dispatches(body) if 0x50<=body[i]<=0x5F)
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers)+sum(BLOCKS) and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Changed extra bitmap")
    planned = [(FIRST,body+base[STOP:LAST]),(guard.CODE,code),(mb.BITMAP,normal),(mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = []
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos==START:
            check(entry["size"]==LAST-START,"Wrong EF tail span")
            spans.append((pos,image[pos:LAST+growth]))
        elif pos!=relocation.HEADER:
            spans.append((pos,image[pos:pos+entry["size"]]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    for n,a,b in updated:
        entry = events.get(f"{n:03X}",{})
        if "copy" in entry:
            check(image[a:b]==bytes.fromhex(entry["copy"]),"Misplaced event")
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["used"][2] += growth
    report["scripts"] += growth
    report["passages"] += 1
    report["by_bank"]["EF"] += sum(BLOCKS)
    report.update(linden=61177,linden_parent=audit["sha256"],linden_shifted=shifted,markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in nxt.free_ranges(image,updated)])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    before = dict(events)
    event = before["853"] = deepcopy(events["853"])
    info = event["supplies"]
    n = info["growth"]
    check(image[FIRST:STOP+n]==bytes.fromhex(info["body"]),"Changed supply text")
    staged = bytearray(image)
    staged[FIRST:STOP] = rom[SOURCE:SOURCE+STOP-FIRST]
    staged[STOP:END] = image[STOP+n:END+n]
    event["live"]["relative"] -= n
    event["live"]["resume"] = f"{RESUME:06X}"
    previous = deepcopy(report)
    previous["events"]["853"]["end"] = f"{mb.BUS+END:06X}"
    mapping = aspen.cursor_map((rom,staged,previous,before,*rest))
    old = list(windows.decode(staged,FIRST,STOP))
    positions = dict(zip(old,(FIRST+i for i in return_check.dispatches(image[FIRST:STOP+n]))))
    check(len(positions)==27,"Broken dispatch correspondence")
    mapping["853"] = {k:mb.BUS+positions.get(v-mb.BUS,v-mb.BUS+n*(v>=STOP+mb.BUS))
                      for k,v in mapping["853"].items()}
    return mapping


def extra(hero):
    shots = birch.extra(hero)
    if hero=="julian":
        shots[26908] = "supplies"
    return shots


def capture(root,label,cart,control=False):
    hero = label.split("-")[0]
    field.capture(root/(label+("-base" if control else "")),hero,cart[1],
                  extra=extra(hero),defer=label.endswith("-late"))


def replay(root,key,source,changed):
    folder = root/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    n = source[3]["853"]["supplies"]["growth"] if changed else 0
    name = guard.CASES[key.split("-")[0]]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(source[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_aspen.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC=f"{NAME+n:06X}",RS_GUARD_WAIT=f"{WAIT+n:06X}",
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   RS_PLACE=f"{source[3]['852']['north']['place']-2:06X}",RS_ACTOR=f"{source[3]['852']['greeting']['actor']-2:06X}",
                   RS_CAMP_SINON=f"{source[3]['852']['vale']['place']-2:06X}",
                   RS_CEDAR=f"{source[3]['852']['cedar']['place']-2:06X}",
                   RS_MAPLE=f"{source[3]['852']['maple']['actor']-2:06X}",
                   RS_WILLOW=" ".join(f"{pc:06X}" for pc in willow.lookups(source,True).values()),
                   RS_BIRCH=f"{source[3]['852']['birch']['actor']-2:06X}",
                   RS_ESCORT=f"{source[3]['852']['escort']['actor']-2:06X}",
                   RS_REQUEST=f"{source[3]['852']['request']['actor']-2:06X}",
                   RS_BROOK=" ".join(f"{i-2:06X}" for i in source[3]["852"]["brook"]["resumes"]),
                   RS_GROVE=f"{source[3]['852']['grove']['actor']-2:06X}",
                   RS_GODWIN=f"{source[3]['852']['north']['godwin']-2:06X}",
                   RS_NORTH=f"{source[3]['852']['north']['actor']-2:06X}")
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Aspen run")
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


def positions():
    """One translated dispatch per original command, including the eleven one-frame skips."""
    data = b"\x24".join(b"".join(cartridge.encode_blocks(row,n,batch.FONT)) for row,n in zip(TEXT,BLOCKS))
    return [mb.BUS+FIRST+i for i in return_check.dispatches(data+prev.SKIP*11)]


def field_mapping(parent,trial):
    pairs = {}
    for key in ("853",*trial[2]["linden_shifted"]):
        old,new = [cart[2]["events"][key] for cart in (parent,trial)]
        start,end = (int(old[k],16) for k in ("start","end"))
        for pc in range(start,end+1):
            if key=="853" and FIRST+mb.BUS<=pc<STOP+mb.BUS:
                continue
            shifted = pc+GROWTH*(pc>=STOP+mb.BUS)
            pairs[(f"{pc:06X}",old["end"][2:])] = (f"{shifted:06X}",new["end"][2:])
    entry = list(windows.decode(parent[1],FIRST,STOP))
    for pc,replacement in zip(entry,positions()):
        pairs[(f"{pc+mb.BUS:06X}","761D")] = (f"{replacement:06X}","7665")
    return pairs


def page():
    return mc.combined.LetteredPage(TEXT,(),glyphs=batch.FONT)


def check_panel(old,new,*,room=False):
    from PIL import Image,ImageChops
    mc.longer_check.verify_ink(new,dict(line=61177,height=3),page(),16,31,9)
    with Image.open(old) as a,Image.open(new) as b:
        diff = ImageChops.difference(a,b)
        check(diff.getbbox() is not None,"Missing supplies edit")
        diff.paste((0,0,0),(16,31,160,79))
        if room:
            # The animated room beyond the dialogue window is independent of its tiles.
            diff = diff.crop((5,28,170,81))
        check(diff.getbbox() is None,"Changed neighboring pixels")
    if room:
        frame = mc.opening_english.verify_tiles(new.with_suffix(".bin").read_bytes(),page(),BLOCKS,
                                                slots=9,height=3,starts=(0,8))
        check(frame==13895,"Stale supplies page")


def verify_field(root,label,parent,trial):
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    pairs = field_mapping(parent,trial)
    check(before.keys()==after.keys() and after[max(after)][:2]==field.FINISH[hero],"Changed field destination")
    for t,row in before.items():
        check(after[t]==row[:4]+pairs.get(row[4:6],row[4:6])+row[6:],f"Changed {label} at {t}")
    if hero=="julian":
        check([after[t][4:6] for t in range(26876,26903)]==[(f"{pc:06X}","7665") for pc in positions()],
              "Wrong supplies dispatches")
        check([t for t,v in after.items() if v[4:6]==("EF74C4","7665")]==list(range(26903,26911))
              and after[26911][4]=="EF74C5" and after[26914][4]=="EF74CF"
              and after[26946][4]=="EF7533" and after[26971][4]=="EF7534","Changed Julian input or lookup")
        check(guard.top_pixels(new/"61192.png")==guard.top_ink(),"Changed Monika address")
    for f in old.glob("*.png"):
        if f.stem=="supplies":
            check_panel(f,new/f.name)
        else:
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+str(f))
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),wait=[26903,26911] if hero=="julian" else None)


def verify_calls(old,new,parent,trial):
    pairs = field_mapping(parent,trial)
    source,target = [[line.split() for line in (path/"calls.tsv").read_text().splitlines()] for path in (old,new)]
    check(len(source)==len(target),"Different dispatch count")
    expected = [(13856+i,f"{pc:06X}") for i,pc in enumerate(positions())]
    expected.extend(((13883,"EF74C4"),(14022,"EF74C5"),(14022,"EF74C6")))
    actual = []
    cursors = [(y,x) for y,width in enumerate(BLOCKS) for x in range(width+1)]
    for a,b in zip(source,target):
        tick = int(a[0])
        a[3],a[4] = pairs.get((a[3],a[4]),a[3:5])
        if 13856<=tick<=14022:
            actual.append((tick,b[3]))
            check(b[2]=="853" and b[4:12]==["7665","01","ED6A83","6A92","00","00","01","0309"],
                  "Wrong supply caller, window or depth")
            y,x = cursors[min(tick-13856,len(cursors)-1)]
            check(b[12:]==[f"{y:02X}{x:02X}","0E" if x else "00"],"Wrong row or column")
            if tick>=13883:
                check(a[12:]==["0208","0E"] and b[12:]==["0107","0E"],"Wrong supply cursor")
            a,b = a[:12],b[:12]
        check(a==b,f"Changed surrounding dispatches at {tick}")
    check(actual==expected,"Changed supply timing")
    return len(target)


def normalize(trace,changed):
    if not changed:
        return trace
    result = []
    for t,kind,value in trace:
        if kind=="event" and value.startswith("853 "):
            check(value=="853 EF 7414 7665","Wrong nested entry")
            value = "853 EF 7414 761D"
        if kind in ("native","bold","buffer","resumed"):
            check("EF74D1 7665" in value,"Wrong saved name return")
            value = value.replace("EF74D1 7665","EF7489 761D")
        result.append((t,kind,value))
    return result


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    history = []
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        expected = {"guard.bin"} | {f"page{i}.bin" for i in range(1,36)}
        check({f.name for f in folder.glob("*.bin")}==expected,"Missing or extra room snapshots")
        trace = normalize(r.read_trace(folder),changed)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        guard.verify_name_log(trace,key,True)
        aspen.verify_names(trace,key,cart)
        history.append(trace)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        steps,seen = mc.observe(folder,cart[1],cart[5],escort_scroll=True,escort_cursor=0xED64BF)
        if changed:
            check(len({p for p in seen if 0xEF745A<p<0xEF74C4})==15,"Missing supplies draws")
        wait = 14056+5*(key=="custom")
        pc = WAIT+GROWTH*changed
        i = next(i for i,row in enumerate(steps) if row[1]==pc)
        check(steps[i][:4]==(wait,pc,0x2C,"853") and steps[i+1][:4]==(14202,pc+1,0x2A,"853"),
              "Changed reply timing")
    check(history[0]==history[1],"Changed grants, nested calls or names")
    records = verify_calls(old,new,parent,trial)
    check_panel(old/"page28.png",new/"page28.png",room=True)
    original = guard.top_pixels(old/"page29.png")
    check(guard.top_pixels(new/"page29.png")==original and (key!="default" or original==guard.top_ink()),
          "Changed live name or following text")
    for f in old.glob("*.bin"):
        if f.name!="page28.bin":
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(wait=13883,resume=14022,records=records)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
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
    (root/"linden.json").write_text(json.dumps(result,indent=2)+"\n")
    return result



def gallery(root):
    from base64 import b64encode
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Supplies at the war camp</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption,a{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Supplies at the war camp</h1><p>Mikhail leaves gear for the party. These pairs show '
           'Julian’s route in Snes9x with matching controller inputs from power-on. The first two '
           'show both input schedules at frame 26,908. The next exchange still uses Monika’s name.</p>',
           '<p><a href="#edited">See the edited names</a></p>']
    def pair(title,old,new,page):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,label in (("Aspen",old),("Linden",new)):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            data = b64encode(path.read_bytes()).decode()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{data}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    pair("Julian · Supplies","julian-base","julian","supplies")
    pair("Julian · Delayed input","julian-late-base","julian-late","supplies")
    pair("Julian · The exchange that follows","julian-base","julian","61192")
    out.append('<h2 id="edited">Assisted Mesen checks</h2><p>These checks run the camp event in Katarina’s room. '
               'The last two pairs substitute native characters when the game looks up Monika. '
               'Both sides receive the same name.</p>')
    pair("Supplies in the test room","default-base","default-trial","page28")
    for key,label in (("default","Default name"),("renamed","Three-byte edit"),("custom","Eight-byte edit")):
        pair(label,key+"-base",key+"-trial","page29")
    (r.WORK/"camp-linden-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-linden-",dir=r.WORK))
    parent = aspen_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
