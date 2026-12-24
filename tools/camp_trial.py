"""One temporary addition to the Menus cartridge, ending at an explicit clear."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from html import escape
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from . import compatibility, dialogue_timing, field_dialogue as field, latest, multibank as mb
from . import regression as r, relocation, return_check, selector, sfc, shop_prompts, window_batch, windows
from .remaster import check

START,STOP = 0x3C27FD,0x3C2829
PAUSE = {"mikhail":7304,"julian":26624,"khalid":24374}


def extra(hero):
    t = PAUSE[hero]
    shots = {t+12:"61099",t+66:"cleared"}
    if hero=="julian":
        shots.update({27090:"name",27112:"reply"})
    return shots


def capture(root,cases):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(field.capture,root/(hero+"-"+key),hero,image,
                            extra=extra(hero),defer=key.endswith("-late"))
                for hero,key,image in cases]
        for job in jobs:
            job.result()


def controls(menus):
    for hero in field.HEROES:
        yield hero,"menus",menus[1]
    yield "julian","menus-late",menus[1]
    yield "julian","pilot-late",compatibility.images(menus)["ending"]


def compile_camp(rom,event):
    """Only accept the previously reviewed pause followed by a same-slot clear."""
    item, = [p for p in event["passages"] if p["line"]==61099]
    check(item.get("issue")=="shared window or exit" and item["cursor"]==[0,0] and
          not item["scrolls"] and (item["width"],item["height"],item["slot"])==(14,4,1)
          and int(item["offset"],16)==START and START+item["size"]==STOP+1,
          "Changed source or window for line 61099")
    check(rom[START-3:START]==bytes.fromhex("4f4029") and
          rom[STOP:STOP+5]==bytes.fromhex("2c4f403b08"),"Missing pause, clear or live name")
    a,b = next((a,b) for n,_,a,b in sfc.event_ranges(rom) if n==0x852)
    ops = windows.decode(rom,a,b)
    original = [op for pc,op in ops.items() if START<=pc<STOP]
    check(len(original)==38 and all(op.glyph or op.code==0x24 for op in original),
          "Changed Japanese drawing steps")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells, = db.execute("SELECT en_cells FROM messages WHERE line=61099").fetchone()
    layout = window_batch.compile_line(sfc.symbols(json.loads(cells)),windows.Window(14,4),len(original))
    check(layout.get("padding")==1 and [row["pixels"] for row in layout["rows"]]==[214,201,131],
          "Changed English page")
    del item["issue"]
    item.update(layout,stop=f"{STOP:06X}")
    edits = [p for p in event["passages"] if "payload" in p]
    blob = window_batch.assemble(rom,ops,edits)
    old = bytes.fromhex(event["copy"])
    pos = item["relative"]
    check(blob==old[:pos]+bytes.fromhex(item["payload"])+old[pos+STOP-START:],
          "Changed script outside the new speech")
    event["copy"] = blob.hex()
    return len(blob)-len(old)


def build(parent=None):
    """Return the standard six build values without writing any cartridge."""
    rom,menus,audit,previous,rows,_ = parent or shop_prompts.build(weapons=True)
    check(audit.get("weapons") and r.sha(menus)==audit["sha256"],"Expected Menus base")
    events = dict(previous)
    events["852"] = deepcopy(events["852"])
    growth = compile_camp(rom,events["852"])
    report = deepcopy(audit)
    old = audit["events"]["852"]
    first,end = (int(old[k],16)-mb.BUS for k in ("start","end"))
    idx, = [i for i,p in enumerate(mb.POOLS) if p<=first<p+mb.SIZE]
    pool = mb.POOLS[idx]
    last = pool+audit["used"][idx]
    check(growth==131 and end<=last and last+growth<=pool+mb.SIZE,"Insufficient script space")
    check(menus[last:last+growth]==rom[last:last+growth]==b"\xff"*growth,"Pool tail in use")
    # Keep the old order, moving only the subsequent copies in this pool.
    new_rows,starts,markers,shifted = [],{},set(),[]
    for n,a,b in rows:
        key = f"{n:03X}"
        if n==0x852:
            check((a,b)==(first,end),"Wrong camp range")
            b += growth
        elif end<=a<last:
            check(b<=last,"Event crosses pool boundary")
            a,b = a+growth,b+growth
            shifted.append(key)
        new_rows.append((n,a,b))
        bounds = dict(start=f"{a+mb.BUS:06X}",end=f"{b+mb.BUS:06X}",size=b-a)
        report["events"][key] = bounds
        if key in events and "copy" in events[key]:
            starts[key] = a
            items = [p for p in events[key]["passages"] if "payload" in p]
            _,bits = return_check.mapping(rom,n,items,bounds)
            markers.update(bits)
    planned = [(first,bytes.fromhex(events["852"]["copy"])+menus[end:last]),
               (mb.TABLE,selector.encode(new_rows)),(mb.BITMAP,mb.bitmap(markers))]
    pilot_end = int(report["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(menus,planned,pilot_end)
    check(all(image[a:b]==bytes.fromhex(events[f"{n:03X}"]["copy"]) for n,a,b in new_rows
              if f"{n:03X}" in starts),"Misplaced event")
    # Publish spans against Rev 1 so other experiments can compose this image.
    spans = []
    for entry in audit["spans"]:
        a = int(entry["offset"],16)
        if a==relocation.HEADER or first<=a<last:
            continue
        spans.append((a,image[a:a+entry["size"]]))
    spans.append(planned[0])
    delta = relocation.audit_spans(rom,image,spans,pilot_end)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    report["directory"] = selector.verify(rom,image,new_rows,table=mb.TABLE)
    report["by_bank"] = dialogue_timing.validate_markers(events,starts,mb.POOLS,image[mb.BITMAP:mb.TABLE])
    report["used"][idx] += growth
    report["scripts"] += growth
    report["passages"] += 1
    report.update(markers=len(markers),camp=61099,menu_parent=audit["sha256"],shifted=shifted)
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,new_rows,markers


def mesen(root,trial):
    """Exercise all dispatch entries and run 852 through the scripted grants."""
    from . import multibank_check as mc
    rom,image,audit,events,rows,markers = trial
    mc.selector_probe.sweep(root/"selector",r.MESEN,rom,image,rows,mb.TABLE)
    mc.marker_probe(root/"markers",image,markers)
    flags = dict(mc.routes(audit))["deep852"]
    for tag,data in (("jp-",rom),("",image)):
        mc.linked_check.replay(root,tag+"deep852",data,**flags)


def run_variant(root,parent,trial):
    """Capture a fresh pair of cartridges. No build files or shared fixtures change."""
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    cases = [*controls(parent),*((hero,"trial",trial[1]) for hero in field.HEROES),
             ("julian","trial-late",trial[1])]
    capture(root,cases)
    mesen(root,trial)
    return verify(root,parent,trial)


def relocated(parent,trial):
    """Normalize every observed cursor, including the end of each moved script."""
    old,new = parent[2]["events"],trial[2]["events"]
    item, = [p for p in trial[3]["852"]["passages"] if p["line"]==61099]
    first = int(old["852"]["start"],16)+item["relative"]
    stop = first+STOP-START
    payload = bytes.fromhex(item["payload"])
    check(parent[1][first-mb.BUS:stop-mb.BUS]==parent[0][START:STOP] and
          trial[1][first-mb.BUS:first-mb.BUS+len(payload)]==payload,"Wrong installed camp script")
    japanese = [first+p for p in windows.decode(parent[0][START:STOP],0,STOP-START)]
    translated = [first+p for p in return_check.dispatches(payload)]
    check(len(japanese)==len(translated)==38,"Changed number of camp dispatches")
    commands = dict(zip(japanese,translated))
    result = {}
    for key,before in old.items():
        after = new[key]
        if before==after:
            continue
        a,b = (int(before[k],16) for k in ("start","end"))
        c,d = (int(after[k],16) for k in ("start","end"))
        for pc in range(a,b+1):
            value = pc+c-a
            if key=="852" and pc>=first:
                if pc>=stop:
                    value += len(payload)-(STOP-START)
                elif pc in commands:
                    value = commands[pc]
                else:
                    continue
            result[(f"{pc:06X}",before["end"][2:])] = (f"{value:06X}",after["end"][2:])
    return item,result,stop


def compare_traces(before,after,moved):
    check(before.keys()==after.keys(),"Different field frame counts")
    for t,row in before.items():
        address = row[4:6]
        expected = row[:4]+moved.get(address,address)+row[6:]
        check(after[t]==expected,f"Changed field state at {t}, expected {expected}, got {after[t]}")


def observe(folder,hero,image):
    check((folder/"image.sha256").read_text().strip()==r.sha(image),"Wrong cartridge "+folder.name)
    data = json.loads((folder/"core.json").read_text())
    expected = {str(t):n for t,n in {**field.shots(hero),**extra(hero)}.items()}
    check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected
          and data["state"].keys()==expected.keys() and data["frames"]==max(field.shots(hero))
          and all(s["hero"]==field.HEROES[hero][1] for s in data["state"].values()),
          "Wrong field replay "+folder.name)
    check({p.stem for p in folder.glob("*.png")}==set(expected.values()),"Wrong picture inventory")
    return field.parse(folder,hero)


def verify_page(before,after,item):
    from PIL import Image,ImageChops
    ink = compatibility.find_ink(after,"snes9x",item)
    check(ink[:2]==(16,15),"Changed speech position")
    with Image.open(before) as original, Image.open(after) as replacement:
        diff = ImageChops.difference(original,replacement)
        check(diff.getbbox() is not None,"Missing translated text")
        diff.paste((0,0,0),(16,15,240,79))
        check(diff.getbbox() is None,"Changed pixels outside the speech")
    return ink


def pair(root,hero,parent,trial,mapping,late=False):
    label = "-late" if late else ""
    old,new = [root/(hero+"-"+k+label) for k in ("menus","trial")]
    before,after = [observe(folder,hero,build[1]) for folder,build in ((old,parent),(new,trial))]
    item,moved,pc = mapping
    compare_traces(before,after,moved)
    t = PAUSE[hero]
    check([i for i,s in before.items() if int(s[4],16)==pc]==list(range(t,t+17)),
          "Wrong input pause")
    check(before[t][:4]==("852","24E",248,168) and int(before[t+17][4],16)==pc+1
          and int(before[t+18][4],16)==pc+3 and before[t+19][4]=="7ED56D",
          "Changed clear or name substitution")
    check(before[max(before)][:2]==field.FINISH[hero],"Wrong final field")
    for path in old.glob("*.png"):
        if path.name!="61099.png":
            check(path.read_bytes()==(new/path.name).read_bytes(),"Changed "+str(path))
    return dict(ink=verify_page(old/"61099.png",new/"61099.png",item),
                frames=len(before),screens=len(list(new.glob("*.png"))),pause=t,clear=t+17)


def check_delay(root,parent,trial):
    pilot = observe(root/"julian-pilot-late","julian",compatibility.images(parent)["ending"])
    menus = field.parse(root/"julian-menus-late","julian")
    normal = field.parse(root/"julian-trial","julian")
    late = field.parse(root/"julian-trial-late","julian")
    check(list(field.transitions(pilot))==list(field.transitions(menus))==list(field.transitions(late)),
          "Late input did not align the field transitions")
    check(pilot[27086][4]=="7ED571" and menus[27086][4]=="FC2A3F","Unexpected name buffer")
    check(all(normal[t]==late[t] for t in range(5500,27091)),"Changed trace before controller test")
    for states,start,stop,entered in ((pilot,27088,27095,27501),(menus,27087,27095,27501),
                                      (late,27087,27095,27501),(normal,27087,27091,27470)):
        check([i for i,s in states.items() if s[4]=="FC2A40"]==list(range(start,stop)) and
              states[stop][4]=="FC2A41" and states[entered][0]=="B3E" and states[entered-1][0]=="B3A",
              "Unexpected live-name timing")


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(image)==report["sha256"]
          for _,image,report,*_ in (parent,trial)),"Wrong parent or trial")
    mapping = relocated(parent,trial)
    routes = {hero:pair(root,hero,parent,trial,mapping) for hero in field.HEROES}
    routes["julian-late"] = pair(root,"julian",parent,trial,mapping,late=True)
    check_delay(root,parent,trial)
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),routes=routes,
                  mesen=verify_mesen(root,trial,mapping[0]))
    (root/"camp.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def verify_mesen(root,trial,item):
    from . import multibank_check as mc
    rom,image,audit,events,rows,markers = trial
    selection = mc.selector_probe.verify(rom,rows,(root/"selector/lookups.tsv").read_text())
    routing = mc.verify_marker_log(root/"markers",markers)
    src,dst = root/"jp-deep852",root/"deep852"
    jp,en = r.read_trace(src),r.read_trace(dst)
    check(jp[-1]==en[-1]==(16500,"done","7"),"Truncated grant test")
    def history(trace):
        return [(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace
                if k in ("event","initial","earned","before","after")]
    check(history(jp)==history(en) and any(k=="after" for _,k,_ in en),"Camp grant changed")
    mc.transfer("deep852",dst,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in rows})
    japanese,_ = mc.observe(src,rom,set())
    translated,seen = mc.observe(dst,image,markers)
    first = int(audit["events"]["852"]["start"],16)+item["relative"]
    payload = bytes.fromhex(item["payload"])
    check(all(first+offset+1 in seen for offset,_,_ in dialogue_timing.draws(payload)[0]),
          "Missing letter dispatch in Mesen")
    for steps,base,blob,offsets in ((japanese,mb.BUS+START,rom[START:STOP],windows.decode(rom[START:STOP],0,STOP-START)),
                                    (translated,first,payload,return_check.dispatches(payload))):
        pos = next(i for i,step in enumerate(steps) if step[1]==base)
        expected = [(base+i,blob[i]) for i in offsets]
        end = base+len(blob)
        check(len(expected)==38 and [row[1:3] for row in steps[pos:pos+38]]==expected,
              "Unexpected camp dispatches")
        stop,clear,name = steps[pos+38:pos+41]
        check(stop[:3]==(13346,end,0x2C) and clear[:3]==(13482,end+1,0x4F)
              and name[:3]==(13483,end+3,0x3B),"Unexpected pause or clear")
        check(all(row[5:8]==("40","01","040E") for row in steps[pos:pos+41])
              and name[-2:]==("0000","00"),"Window not reset")
    lines = tuple(row["text"] for row in item["rows"])
    page = mc.combined.LetteredPage(lines,(),glyphs=mc.batch.FONT)
    frame = mc.opening_english.verify_tiles((dst/"page26.bin").read_bytes(),page,(14,13,9),
                                           slots=14,height=4,starts=(2,16,29))
    check(frame==13358,"Wrong Mesen page capture")
    check((src/"page27.bin").read_bytes()==(dst/"page27.bin").read_bytes(),"Stale tiles after clear")
    return dict(selection=selection,routing=routing,pause=13346,clear=13482,tiles=224)


def gallery(root):
    """Keep image paths local so rechecking does not export any game assets."""
    def pair(title,hero,a,b,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for version in (a,b):
            src = root/f"{hero}-{version}"/(page+".png")
            check(src.is_file(),"Missing gallery image")
            url = escape(os.path.relpath(src,r.WORK))
            out.append(f'<img alt="{hero} {version} {page}" src="{url}"> ')
    out = ['<!doctype html><meta charset="utf-8"><title>War camp trial</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>War camp · line 61099</h1><p>Menus on the left, the trial on the right. '
           'All three Snes9x routes start at power-on and use controller inputs only.</p>']
    for hero in ("mikhail","julian","khalid"):
        pair(f"{hero.title()} · frame {PAUSE[hero]+12}",hero,"menus","trial","61099")
    pair("The following page · frame 7370","mikhail","menus","trial","cleared")
    out.append("<h1>Julian’s timing test</h1><p>Both sides use the trial. "
               "A is pressed on frame 27090 on the left and 27094 on the right. "
               "The four-frame change also affects when the following reply can advance.</p>")
    pair("Live name · frame 27090","julian","trial","trial-late","name")
    pair("Next reply · frame 27112","julian","trial","trial-late","reply")
    pair("After camp · frame 27800","julian","trial","trial-late","after")
    (r.WORK/"camp-trial-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-trial-",dir=r.WORK))
    parent = shop_prompts.build(weapons=True)
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
