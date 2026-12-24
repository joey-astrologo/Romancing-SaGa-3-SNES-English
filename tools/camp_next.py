"""War camp challenge and a second set of bank-local script pools on Roster."""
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

from . import batch, camp_guard as guard, camp_loanne as loanne, camp_trial as camp
from . import field_dialogue as field, latest, multibank as mb, multibank_check as mc
from . import regression as r, relocation, return_check, roster, selector, storage, window_batch, windows
from .remaster import check

EXTRA = ((0x21AA00,1536),(0x2D5C00,1024),(0x2F8800,1536))
CODE,BITMAP,STUB = 0x215900,0x215A00,0x2DFE74
ROBIN,START,END = 0x2D6000,0x2D65F5,0x2D6A92
HALT,QUESTION,WAIT = 0x2D681E,0x2D6845,0x2D6853
DEST = EXTRA[0][0]


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nextra.o\n")
        subprocess.run(["wla-65816","-o","extra.o",r.ROOT/"asm/camp_next.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","extra.bin"],cwd=root,check=True)
        code = (root/"extra.bin").read_bytes()
    check(0<len(code)<=BITMAP-CODE,"Overflow code overlaps bitmap")
    return code


def bitmaps(markers):
    normal = set()
    overflow = bytearray(512)
    for addr in markers:
        pos = addr-mb.BUS-1
        index = 0
        for base,size in EXTRA:
            if base<=pos<base+size:
                byte,bit = divmod(index+pos-base,8)
                overflow[byte] |= 1<<bit
                break
            index += size
        else:
            normal.add(addr)
    return mb.bitmap(normal),bytes(overflow)



def free_ranges(image,rows):
    """Return half-open file offsets within each independently routed region."""
    regions = [(a,mb.SIZE) for a in mb.POOLS]+list(EXTRA)
    # The extra ED region ends exactly at the regular ED pool. Event 852
    # can span both because the CPU looks up each marker independently.
    boundary = mb.POOLS[1]
    scripts = []
    for n,a,b in rows:
        if n in batch.PILOT:
            continue
        if n==0x852 and a<boundary<b:
            check(EXTRA[1][0]<=a and sum(EXTRA[1])==boundary and b<=boundary+mb.SIZE,
                  "Invalid camp extension")
            scripts.extend(((a,boundary),(boundary,b)))
        else:
            scripts.append((a,b))
    scripts.sort()
    check(all(sum(lo<=a<b<=lo+size for lo,size in regions)==1 for a,b in scripts),
          "Script crosses a marker region")
    result = []
    for lo,size in regions:
        cursor = lo
        for a,b in scripts:
            if lo<=a<lo+size:
                check(cursor<=a,"Overlapping script allocations")
                if cursor<a:
                    result.append((cursor,a))
                cursor = b
        if cursor<lo+size:
            result.append((cursor,lo+size))
    check(all(image[a:b]==b"\xff"*(b-a) for a,b in result),"Occupied script gap")
    return result


def compile_pair(rom,base,report):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        free = storage.runs(rom,storage.reserved(db,rom,report))
        lines = {n:json.loads(en) for n,en in db.execute(
            "SELECT line,en_cells FROM messages WHERE line IN (61038,61059)")}
    for addr,size in (*EXTRA,(CODE,768)):
        check(any(a<=addr and addr+size<=b for a,b in free)
              and base[addr:addr+size]==b"\xff"*size,f"Occupied extra space {addr:06X}")
    check(lines=={61038:["Halt!","*pause","*newline"],
                 61059:["Are you not the man known as the Tornado?","*pause"]},
          "Changed challenge source")
    check(base[HALT-1:WAIT+9]==rom[0x3C2746:0x3C2785] and
          base[HALT+4:HALT+6]==b"\x2c\x24" and base[WAIT:WAIT+2]==b"\x2c\x3c",
          "Changed challenge scene")
    result = []
    for n,count,pc,stop in ((61038,3,0x3C2747,0x3C274B),(61059,14,0x3C276E,0x3C277C)):
        layout = window_batch.compile_line(lines[n][:1],windows.Window(9,2),count,extend=True)
        check("payload" in layout and len(windows.decode(rom,pc,stop))==count,"Invalid layout")
        result.append(dict(layout,line=n,offset=f"{pc:06X}",stop=f"{stop:06X}"))
    check(result[0]["padding"]==1 and result[1]["extra"]==1 and
          [row["pixels"] for item in result for row in item["rows"]]==[26,144,87],"Changed draws")
    return result


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or roster.build()
    check(audit.get("loanne")==61108 and r.sha(base)==audit["sha256"],"Wrong Roster image")
    pair = compile_pair(rom,base,audit)
    first,second = [bytes.fromhex(p["payload"]) for p in pair]
    blob = base[START:HALT]+first+base[HALT+4:QUESTION]+second+base[WAIT:END]
    growth = len(blob)-(END-START)
    start = START-growth
    check(growth==61 and start>=ROBIN and
          base[mb.CODE:STUB]==mb.assemble() and base[STUB:STUB+4]==b"\xff"*4,"Changed dispatch or script")
    report = deepcopy(audit)
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(base[START:END]==bytes.fromhex(event["copy"]) and
          base[ROBIN:START]==bytes.fromhex(events["636"]["copy"]),"Changed script bounds")
    event["copy"] = blob.hex()
    event["place"]["relative"] += growth
    event["challenge"] = pair
    for p in event["passages"]:
        if "payload" in p:
            check(START+p["relative"]>=WAIT,"Unexpected earlier passage")
            p["relative"] += growth
    pair[0]["relative"] = HALT-START
    pair[1]["relative"] = WAIT-len(second)-start
    updated = []
    for n,a,b in rows:
        if n==0x636:
            a,b = DEST,DEST+START-ROBIN
        elif n==0x852:
            a = start
        key = f"{n:03X}"
        updated.append((n,a,b))
        report["events"][key] = dict(start=f"{mb.BUS+a:06X}",end=f"{mb.BUS+b:06X}",size=b-a)
    bits = set()
    for addr in markers:
        pos = addr-mb.BUS-1
        check(not START<=pos<WAIT,"Earlier marker overlaps edit")
        bits.add(addr+(DEST-ROBIN if ROBIN<=pos<START else 0))
    for item,data in zip(pair,(first,second)):
        bits.update(mb.BUS+start+item["relative"]+k+1 for k in return_check.dispatches(data)
                    if 0x50<=data[k]<0x60)
    check(len(bits)==len(markers)+17,"Missing challenge markers")
    normal,extra = bitmaps(bits)
    code = assemble()
    stub = bytes.fromhex("5c0059e1")
    planned = [(ROBIN,rom[ROBIN:start]+blob),(DEST,base[ROBIN:START]),(mb.BITMAP,normal),
               (mb.TABLE,selector.encode(updated)),(CODE,code),(BITMAP,extra),(STUB,stub),
               (mb.CODE+0x2E,b"\x45"),(mb.CODE+0x33,b"\x40")]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(CODE,code),(BITMAP,extra),(STUB,stub),(DEST,base[ROBIN:START])]
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            spans.append((pos,image[pos:pos+entry["size"]]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for k in ("sha256","checksum","changed_bytes","spans"):
        report[k] = delta[k]
    for n,a,b in updated:
        old = events.get(f"{n:03X}",{})
        if "copy" in old:
            check(image[a:b]==bytes.fromhex(old["copy"]),"Misplaced event")
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["used"][1] -= start-ROBIN
    report["by_bank"] = {f"{bank:02X}":sum(p>>16==bank for p in bits) for bank in (0xE1,0xED,0xEF)}
    report["scripts"] += growth
    report["passages"] += 2
    free = free_ranges(image,updated)
    check(sum(b-a for a,b in free)==4384,"Changed available script space")
    report.update(challenge=[61038,61059],challenge_parent=r.sha(base),markers=len(bits),
                  overflow_used=[START-ROBIN,0,0],script_gaps=[(f"{a:06X}",b-a) for a,b in free])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Challenge patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    scene = deepcopy(events["852"])
    scene["passages"].extend(scene["challenge"])
    return loanne.cursor_map((rom,image,report,{**events,"852":scene},*rest))


def extra(hero):
    tick = camp.PAUSE[hero]-311
    return {**camp.extra(hero),tick+15:"61038",tick+71:"61059"}


def capture(root,label,source,control=False):
    hero = label.split("-")[0]
    field.capture(root/(label+("-base" if control else "")),hero,source[1],extra=extra(hero),
                  defer=label.endswith("-late"))


def test_bits():
    # Exercise both ends of each range and different bits in every byte.
    return {mb.BUS+base+i+1 for n,(base,size) in enumerate(EXTRA)
            for i in range(size) if i in (0,size-1) or (i*173+n*11+i//8)%23<10}


def probe(folder,trial,synthetic):
    """Use the same native-mode entry and return checks as the original marker sweep."""
    from . import cartridge
    folder.mkdir()
    image = bytearray(trial[1])
    image[0xFF00:0xFF04] = bytes.fromhex("5c001cc0")
    init = bytes.fromhex("78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A2 5A A5 A0 A5 5A 4C 20 1C")
    image[0x1C00:0x1C00+len(init)] = init
    image[0x1C20:0x1C26] = bytes.fromhex("E2 20 5C F7 1F FF")
    for pos in (mb.LATIN,cartridge.EXCHANGE_CODE):
        image[pos:pos+4] = bytes.fromhex("5C 20 1C C0")
    if synthetic:
        image[BITMAP:BITMAP+512] = bitmaps(test_bits())[1]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"probe.sfc"
        target.write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=60",target,r.TEST/"markers_next.lua"],
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)),cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=75)


def probes(root,trial):
    mc.selector_probe.sweep(root/"selector",r.MESEN,trial[0],trial[1],trial[4],mb.TABLE)
    mc.marker_probe(root/"markers",trial[1],trial[5])
    probe(root/"overflow",trial,False)
    probe(root/"pattern",trial,True)


def verify_probe(folder,bits):
    expected = b"".join(b"0"+bytes(49 if mb.BUS+a+i+1 in bits else 48 for i in range(size))+b"0"
                       for a,size in EXTRA)
    check((folder/"routes.bin").read_bytes()==expected+b"0"*(2*len(expected)),"Bad overflow CPU routing")
    return expected.count(b"1")


def run_variant(root,parent,trial):
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(2) as pool:
        jobs = []
        for cart,tag in ((parent,"-base"),(trial,"-trial")):
            jobs.extend(pool.submit(capture,root,k,cart,cart is parent) for k in guard.ROUTES)
            name = "robin-base" if cart is parent else "robin"
            jobs.append(pool.submit(mc.linked_check.replay,root,name,cart[1],
                                    **dict(mc.routes(cart[2]))["follow636"]))
            jobs.extend(pool.submit(guard.replay,root,k+tag,cart,True) for k in guard.CASES)
        for job in jobs:
            job.result()
    probes(root,trial)
    return verify(root,parent,trial)


def positions(parent,trial):
    old,new = loanne.cursor_map(parent),cursor_map(trial)
    result = {}
    for key in ("636","852"):
        a,b = (cart[2]["events"][key]["end"][2:] for cart in (parent,trial))
        start,end = (int(parent[2]["events"][key][k],16) for k in ("start","end"))
        for pc in range(start,end+1):
            if key=="636":
                delta = DEST-ROBIN
            elif pc<HALT+mb.BUS:
                delta = -61
            elif HALT+mb.BUS+4<=pc<QUESTION+mb.BUS:
                delta = -54
            else:
                continue
            result[(f"{pc:06X}",a)] = (f"{pc+delta:06X}",b)
        for source,value in old[key].items():
            target = (f"{new[key][source]:06X}",b)
            check(result.setdefault((f"{value:06X}",a),target)==target,"Changed dispatch map")
    return result


LINES = ("Halt!","Are you not the man known","as the Tornado?")


def field_trace(path,hero,cart):
    check((path/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong controller cartridge")
    data = json.loads((path/"core.json").read_text())
    expected = {str(i):k for i,k in {**field.shots(hero),**extra(hero)}.items()}
    check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected and
          data["state"].keys()==expected.keys() and data["frames"]==max(field.shots(hero))
          and all(v["hero"]==field.HEROES[hero][1] for v in data["state"].values())
          and {p.stem for p in path.glob("*.png")}==set(expected.values()),"Wrong route or captures")
    return field.parse(path,hero)


def verify_field(root,label,parent,trial,moved):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    tick = camp.PAUSE[hero]-311
    for shift,states,pc in ((0,before,"ED6822"),(1,after,"ED67EC")):
        check([t for t,x in states.items() if x[4]==pc]==list(range(tick,tick+28)) and
              [t for t,x in states.items() if x[4]=="ED6853"]==list(range(tick+55+shift,tick+88))
              and states[tick+88][4]=="ED6854" and states[max(states)][:2]==field.FINISH[hero],
              "Changed challenge wait")
    # The extra draw consumes the first tick of the following input wait.
    sample = dict(before)
    sample[tick+55] = (*before[tick+55][:4],"ED6850",*before[tick+55][5:])
    check(after[tick+55]==sample[tick+55],"Wrong final draw")
    del sample[tick+55]
    camp.compare_traces(sample,{t:after[t] for t in sample},moved)
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem not in ("61038","61059","61063"):
            check(path.read_bytes()==target.read_bytes(),"Changed "+str(path))
            continue
        short = path.stem=="61038"
        item = dict(line=path.stem,width=9,height=3,rows=[dict(text=s) for s in LINES[:1 if short else 3]])
        ink = camp.compatibility.find_ink(target,"snes9x",item)
        check(ink==(16,31,138 if short else 1141),"Changed challenge ink")
        with Image.open(path) as a, Image.open(target) as b:
            diff = ImageChops.difference(a,b)
            check(diff.getbbox() is not None,"Missing new text")
            diff.paste((0,0,0),(16,31,160,79))
            check(diff.getbbox() is None,"Changed surrounding pixels "+str(path))
    return dict(frames=len(before),pictures=len(list(new.glob("*.png"))),
                halt=tick,question=tick+56,resume=tick+88)


def verify_calls(old,new,moved,*,challenge):
    before,after = [list(mc.linked_check.records(p)) for p in (old,new)]
    if challenge:
        i = next(j for j,v in enumerate(after) if v[0]==11889)
        check(after[i][:6]==(11889,"step",0x852,0xED6850,0x6A92,0) and
              after[i+1][:4]==(11890,"step",0x852,0xED6853),"Wrong last block or pause")
        after.pop(i)
    check(len(before)==len(after),"Wrong call count")
    for a,b in zip(before,after):
        delay = int(challenge and a[0]==11889)
        check((a[0]+delay,a[1],a[2],a[5])==(b[0],b[1],b[2],b[5]),"Changed call or timing")
        for off in (3,6):
            p = (f"{a[off]:06X}",f"{a[off+1]:04X}")
            q = (f"{b[off]:06X}",f"{b[off+1]:04X}")
            check(moved.get(p,p)==q,f"Changed cursor at {a[0]} {p} -> {q}")
    return len(before)


def verify_room(root,key,parent,trial,moved):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories = []
    for path,cart in ((old,parent),(new,trial)):
        check((path/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room cartridge")
        trace = r.read_trace(path)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        histories.append([(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace])
        guard.verify_name_log(trace,key,True)
        mc.transfer("deep852",path,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        loanne.verify_place(path,cart,True)
    check(histories[0]==histories[1],"Changed supply or name")
    calls = verify_calls(old,new,moved,challenge=True)
    steps,seen = mc.observe(new,trial[1],trial[5])
    check(len({p for p in seen if 0xED67E1<p<=0xED6853})==17,"Missing draws")
    for tick,pc,code in ((11714,0xED67EC,44),(11862,0xED67ED,36),
                         (11890,0xED6853,44),(12042,0xED6854,60)):
        check(any(s[:4]==(tick,pc,code,"852") for s in steps),"Changed pause or newline")
    for name,lines,blocks,tick in (("page19",LINES[:1],(2,),11726),("page20",LINES,(2,9,6),11902)):
        page = mc.combined.LetteredPage(lines,(),glyphs=batch.FONT)
        frame = mc.opening_english.verify_tiles((new/(name+".bin")).read_bytes(),page,blocks,
                                                starts=(2,4,13),slots=9)
        check(frame==tick,"Stale challenge screen")
        mc.longer_check.verify_ink(new/(name+".png"),dict(line=name,height=3),page,64,111,9)
    for path in old.glob("*.bin"):
        if path.stem not in ("page19","page20"):
            check(path.read_bytes()==(new/path.name).read_bytes(),"Changed adjacent page "+path.name)
    return calls


def verify_robin(root,trial,moved):
    old,new = root/"robin-base",root/"robin"
    calls = verify_calls(old,new,moved,challenge=False)
    check(r.read_trace(old)[-1]==r.read_trace(new)[-1]==(14940,"done","7"),"Incomplete Robin replay")
    _,seen = mc.observe(new,trial[1],trial[5])
    check(len([addr for addr in seen if 0xE1AA00<addr<=0xE1AFF5])==64,"Missing moved Robin draws")
    screens = list(old.glob("page*.bin"))
    check(screens and all(p.read_bytes()==(new/p.name).read_bytes() for p in screens),"Changed Robin tiles")
    return dict(calls=calls,pages=len(screens))


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    moved = positions(parent,trial)
    markers = mc.verify_marker_log(root/"markers",trial[5])
    extra_hits = verify_probe(root/"overflow",trial[5])
    check(extra_hits+markers["english"]==len(trial[5]),"Missing marker coverage")
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  routes={k:verify_field(root,k,parent,trial,moved) for k in guard.ROUTES},
                  mesen={k:verify_room(root,k,parent,trial,moved) for k in guard.CASES},
                  robin=verify_robin(root,trial,moved),
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra_hits,pattern=verify_probe(root/"pattern",test_bits()))
    (root/"challenge.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>The Tornado · war camp</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>The Tornado · lines 61038 and 61059</h1><p>Roster on the left, the trial on the right. '
           'Snes9x replays start from power-on and use controller inputs only. The party stops, '
           'then the full question appears under “Halt!” in the same window.</p>']
    def pair(title,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (a,b):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{label} {page}"> ')
    pair("Julian · challenge","julian-base","julian","61038")
    for hero in ("julian","khalid","mikhail"):
        pair(hero.title()+" · question",hero+"-base",hero,"61059")
    pair("Julian · reply","julian-base","julian","61063")
    out.append("<p>Mesen uses a redirected interaction. The location changes the position of the windows.</p>")
    pair("Assisted camp scene","default-base","default-trial","page20")
    pair("Moving Robin’s script · unchanged dialogue","robin-base","robin","page5")
    (r.WORK/"camp-next-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-next-",dir=r.WORK))
    parent = roster.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
