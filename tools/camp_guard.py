"""Test the live Monika address in event 853 on the Commands cartridge."""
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

from . import batch, camp_trial as camp, cartridge, command_preview, field_dialogue as field
from . import latest, multibank as mb, multibank_check as mc, name_window, regression as r
from . import relocation, return_check, selector, storage
from .remaster import check

HOOK,CODE,MASKS = 0x3A5B3C,0x2DCE80,0x2DCF40
FIRST,STOP = 0x2F747F,0x2F7488
COMMAND = bytes.fromhex("4a06")
DEFAULT = bytes.fromhex("a49787")


def assemble(resume,limit):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Resume={resume&65535}","-D",f"Limit={limit&65535}",
                        "-o","name.o",r.ROOT/"asm/camp_guard.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Camp routine overlaps mask data")
    return code


def speech(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute(
            "SELECT ja_cells,en_cells FROM messages WHERE line=61185").fetchone())
        name, = db.execute("SELECT archive_en FROM slots WHERE category='characters' AND slot=6").fetchone()
        free = storage.runs(rom,storage.reserved(db,rom,audit))
    check(any(a<=CODE and b>=MASKS+192 for a,b in free),"Overlap in camp name space")
    check(ja==["*NPCname $06",";モニカ","を","*newline","頼むぞ。"] and
          en[:3]==["Guard ","*NPCname $06"," with your life."] and not any(en[3:]) and name=="Monika",
          "Changed Steam speech")
    check(rom[0x3D14B0:0x3D14B8]==DEFAULT+b"P"*5 and
          base[FIRST-2:STOP+4]==bytes.fromhex("4f40 4a06 7c 24 20ef70c1e7 3c0a12a3"),
          "Unexpected camp name or window")
    check(base[HOOK-4:HOOK+7]==bytes.fromhex("c902 d054 ad24d5 c9fc d04d") and
          base[0x3A5CAC:0x3A5CB5]==bytes.fromhex("aca5d5 b9c2d5 29ff00"),
          "Changed existing renderer")
    prefix = b"".join(cartridge.encode_blocks(en[0].rstrip(),2,batch.FONT))
    suffix = b"".join(cartridge.encode_blocks(en[2].lstrip(),5,batch.FONT))
    masks = name_window.default_masks(" "+name,batch.FONT,3)
    return prefix,suffix,masks


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or command_preview.builds()[1]
    check(audit.get("camp")==61099 and r.sha(base)==audit["sha256"],"Wrong Commands base")
    prefix,suffix,masks = speech(rom,base,audit)
    check(len(masks)==192 and base[CODE:MASKS+192]==rom[CODE:MASKS+192],
          "Busy camp renderer space")
    resume = FIRST+len(prefix)+2
    body = prefix+COMMAND+b"\x24"+suffix
    growth = len(body)-(STOP-FIRST)
    report = deepcopy(audit)
    start,end = (int(audit["events"]["853"][k],16)-mb.BUS for k in ("start","end"))
    last = mb.POOLS[2]+audit["used"][2]
    check(start==0x2F7414 and end==0x2F7603 and last+growth<=mb.POOLS[2]+mb.SIZE
          and base[last:last+growth]==b"\xff"*growth,"Camp event pool changed")
    code = assemble(resume,end+growth)
    shifted = []
    new_rows = []
    for n,a,b in rows:
        key = f"{n:03X}"
        if n==0x853:
            b += growth
        elif end<=a<last:
            check(b<=last,"Overlapping event end")
            a,b = a+growth,b+growth
            shifted.append(key)
        new_rows.append((n,a,b))
        report["events"][key] = dict(start=f"{mb.BUS+a:06X}",end=f"{mb.BUS+b:06X}",size=b-a)
    bits = {p+growth if STOP<=p-mb.BUS-1<last else p for p in markers}
    added = {mb.BUS+a+i+1 for a,data in ((FIRST,prefix),(resume+1,suffix))
             for i in return_check.dispatches(data)}
    check(len(added)==7 and not bits&added,"Wrong speech markers")
    bits.update(added)
    planned = [(HOOK,b"\x5c"+(mb.BUS+CODE).to_bytes(3,"little")+b"\xea"),(CODE,code),(MASKS,masks),
               (FIRST,body+base[STOP:last]),(mb.BITMAP,mb.bitmap(bits)),(mb.TABLE,selector.encode(new_rows))]
    pilot_end = int(report["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot_end)
    spans = [(CODE,code),(MASKS,masks),(start,image[start:last+growth])]
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER and not start<=pos<last:
            spans.append((pos,image[pos:pos+entry["size"]]))
    delta = relocation.audit_spans(rom,image,spans,pilot_end)
    for k in ("sha256","checksum","changed_bytes","spans"):
        report[k] = delta[k]
    events = dict(original)
    event = events["853"] = deepcopy(original["853"])
    event["copy"] = image[start:end+growth].hex()
    for p in event["passages"]:
        if "payload" in p:
            check(p["relative"]+start>=STOP,"Unexpected earlier translation")
            p["relative"] += growth
    event["live"] = dict(line=61185,relative=FIRST-start,resume=f"{resume+mb.BUS:06X}",body=body.hex())
    for n,a,b in new_rows:
        e = events.get(f"{n:03X}",{})
        if "copy" in e:
            check(image[a:b]==bytes.fromhex(e["copy"]),"Misplaced event")
    report["directory"] = selector.verify(rom,image,new_rows,table=mb.TABLE)
    report["used"][2] += growth
    report["by_bank"]["EF"] += len(added)
    report["scripts"] += growth
    report["passages"] += 1
    report.update(guard=61185,guard_parent=audit["sha256"],guard_shifted=shifted,markers=len(bits))
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Trial IPS failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,new_rows,bits


CASES = {"default":"","custom":"a49787a6a982ae8c","renamed":"a49788"}


def replay(root,key,source,trial):
    folder = root/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    name = CASES[key.split("-")[0]]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"test.sfc"
        target.write_bytes(source[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_guard.lua"),
                   RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",RS_GUARD_PC="EF7487" if trial else "EF747F",
                   RS_GUARD_WAIT="EF74EB" if trial else "EF74D1")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=240",target,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=270,check=True)
        check(target.read_bytes()==source[1],"Trial modified")
    (folder/"image.sha256").write_text(r.sha(source[1])+"\n")
    print(key,flush=True)


def cursor_map(trial):
    """Provide compatibility.compare_state with mappings for the mixed script."""
    rom,image,report,events,*_ = trial
    live = events["853"]["live"]
    body = bytes.fromhex(live["body"])
    growth = len(body)-(STOP-FIRST)
    event = report["events"]["853"]
    start,limit = (int(event[k],16) for k in ("start","end"))
    first = start+live["relative"]
    check(first==mb.BUS+FIRST and image[FIRST:FIRST+len(body)]==body and
          body[8:11]==COMMAND+b"\x24","Missing live speech")
    # Construct the map before installing the live edit. The only fully
    # corresponding instruction inside this speech is the same name fetch.
    staged = deepcopy(report)
    staged["events"]["853"]["end"] = f"{limit-growth:06X}"
    moved = camp.compatibility.cursor_map((rom,image,staged,events))
    region = {}
    for original,address in moved["853"].items():
        if address==first:
            check(rom[original-mb.BUS:original-mb.BUS+2]==COMMAND,"Wrong original command")
            region[original] = first+8
        elif address<first or address>=STOP+mb.BUS:
            region[original] = address+growth*(address>=STOP+mb.BUS)
    check(max(region.values())==limit and first+8 in region.values(),"Invalid live cursor map")
    moved["853"] = region
    return moved

ROUTES = (*field.HEROES,"julian-late")


def run_variant(root,parent,trial):
    """Fresh controller pairs followed by an assisted comparison and CPU sweeps."""
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(2) as pool:
        for build_data,tag in ((parent,"-base"),(trial,"")):
            jobs = []
            for label in ROUTES:
                hero = label.split("-")[0]
                jobs.append(pool.submit(field.capture,root/(label+tag),hero,build_data[1],
                                        extra=camp.extra(hero),defer=label.endswith("-late")))
            for job in jobs:
                job.result()
        for build_data,tag in ((trial,"-trial"),(parent,"-base")):
            jobs = [pool.submit(replay,root,key+tag,build_data,tag=="-trial") for key in CASES]
            for job in jobs:
                job.result()
    mc.selector_probe.sweep(root/"selector",r.MESEN,trial[0],trial[1],trial[4],mb.TABLE)
    mc.marker_probe(root/"markers",trial[1],trial[5])
    return verify(root,parent,trial)


def field_states(before,after,parent,trial,hero):
    """Two extra draws consume two ticks of the same wait. Check every other tick."""
    check(before.keys()==after.keys(),"Different field frame counts")
    pairs = {}
    for key in ["853",*trial[2]["guard_shifted"]]:
        a,b = (int(parent[2]["events"][key][k],16) for k in ("start","end"))
        c,d = (int(trial[2]["events"][key][k],16) for k in ("start","end"))
        for pc in range(a,b+1):
            other = pc+(d-b if pc>=mb.BUS+STOP else c-a)
            pairs[(f"{pc:06X}",f"{b&65535:04X}")] = (f"{other:06X}",f"{d&65535:04X}")
    if hero=="julian":
        # Include the transfer to the lower window. The field poll can sample
        # a command twice when a draw straddles a video frame.
        for trace,prefix,suffix,end,wait,tick in (
                (before,[0x747F],[0x7481,0x7482,0x7483,0x7485,0x7486,0x7487,
                                  0x7488,0x7488,0x748B,0x748C,0x7490,0x7494],"7603","EF74D1",26944),
                (after,[0x747F,0x7483,0x7487],[0x7489,0x748A,0x748E,0x7493,0x7498,0x749E,
                                                0x749E,0x74A2,0x74A2,0x74A5,0x74A6,0x74AA],
                 "761D","EF74EB",26946)):
            pcs = [(f"EF{x:04X}",end) for x in prefix]
            pcs.extend((f"7E{x:04X}","D570") for x in range(0xD56D,0xD571))
            pcs.extend((f"EF{x:04X}",end) for x in suffix)
            check([trace[26912+i][4:6] for i in range(len(pcs))]==pcs,"Changed field name sequence")
            check([i for i,s in trace.items() if s[4]==wait]==list(range(tick,26971))
                  and int(trace[26971][4],16)==int(wait,16)+1,"Changed Julian wait or close")
    for t,old in before.items():
        entry = old
        if hero=="julian" and 26912<=t<=26930:
            check(old[:4]==("853","24F",560,216) and old[6]==1,"Wrong war camp")
            check(after[t][:4]+after[t][6:]==old[:4]+old[6:],"Changed state during speech")
            continue
        if hero=="julian" and 26931<=t<=26945:
            entry = before[t-2]
        expected = old[:4]+pairs.get(entry[4:6],entry[4:6])+old[6:]
        check(after[t]==expected,f"Unexpected field state at {t}, expected {expected}, got {after[t]}")
    check(after[max(after)][:2]==field.FINISH[hero],"Changed destination")


def top_pixels(path):
    from .grant_check import foreground
    white = foreground(path)
    return {(x,y) for y in range(48) for x in range(144) if white[(31+y)*256+16+x]}


def top_ink(custom=None,length=3):
    from . import latin
    # Monika starts in a fresh 16px block. The stock renderer uses
    # 14px advances and its first Japanese glyph starts at pixel 30.
    head = latin.compose("Guard",batch.FONT)[0]
    if custom is None:
        name = {(x+32,y) for x,y in latin.compose(" Monika",batch.FONT)[0]}
    else:
        name = {(x+30,y) for x,y in custom if y<16 and x<14*length}
        check(name and max(x for x,y in name)<144,"Clipped custom name")
    suffix = {(x,y+(32 if length==8 else 16))
              for x,y in latin.compose("with your life.",batch.FONT)[0]}
    return head | name | suffix


def verify_field(root,label,parent,trial):
    from PIL import Image,ImageChops
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (camp.observe(path,hero,data[1]) for path,data in ((old,parent),(new,trial)))
    field_states(before,after,parent,trial,hero)
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem!="61192":
            check(path.read_bytes()==target.read_bytes(),"Changed "+str(path))
            continue
        check(top_pixels(target)==top_ink(),"Incorrect Guard text")
        with Image.open(path) as source, Image.open(target) as translated:
            diff = ImageChops.difference(source,translated)
            check(diff.getbbox() is not None,"Missing translated speech")
            diff.paste((0,0,0),(16,31,160,79))
            check(diff.getbbox() is None,"Changed outside guard speech")
    return dict(frames=len(after),pictures=len(list(new.glob("*.png"))),
                wait=[26944,26946,26971] if hero=="julian" else None)


def verify_name_log(trace,key,changed):
    name = CASES[key].upper() or DEFAULT.hex().upper()
    length = len(name)//2
    t = 14025 if changed else 14023
    saved = "EF7489 761D" if changed else "EF7481 7603"
    old = "07 8791A99650505050"
    source = "06 "+name+"50"*(8-length) if CASES[key] else old
    lookup = [(i,k,v) for i,k,v in trace if k in ("lookup","restored")]
    check(lookup==[(t,"lookup",source),(t+1,"restored",old)],"Changed lookup or restore")
    tag = "bold" if changed and key=="default" else "native"
    actual = [(i,k,v[:-16]+v[-16:][:len(name)]) for i,k,v in trace
              if k in ("buffer","native","bold","resumed")]
    end = f"{0xD56D+length:04X}"
    expected = [(t+1,"buffer",f"7ED56D {end} 02 {saved} {name}")]
    for j in range(1,length+1):
        # FF2006 executes fifteen times per native glyph.
        expected.extend([(t+j,tag,f"{0x7ED56D+j:06X} {end} 02 {saved} {name}")]*
                        (15 if tag=="native" else 1))
    expected.append((t+length+2,"resumed",f"{saved} 01 {saved} {name}"))
    check(actual==expected,"Changed name dispatches or saved return")


def verify_room(root,key,parent,trial):
    from . import opening_fit
    src,dst = root/(key+"-base"),root/(key+"-trial")
    history = []
    custom = key=="custom"
    original = top_pixels(src/"page29.png")
    ink = top_ink(original,len(CASES[key])//2) if CASES[key] else top_ink()
    check(top_pixels(dst/"page29.png")==ink,"Incorrect name or suffix")
    for changed,(folder,cart) in enumerate(((src,parent),(dst,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room cartridge")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),
              "Incomplete grant fixture")
        history.append([(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace
                        if k in ("event","initial","earned","before","after","fixture")])
        verify_name_log(trace,key,changed)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        steps,seen = mc.observe(folder,cart[1],cart[5])
        wait = 14054+5*custom+2*changed
        pc = 0xEF74EB if changed else 0xEF74D1
        i = next(i for i,row in enumerate(steps) if row[1]==pc)
        check(steps[i][:4]==(wait,pc,0x2C,"853") and steps[i+1][:4]==(14202,pc+1,0x2A,"853"),
              "Changed pause or close")
        if changed:
            selected = {pos for pos in cart[5] if mb.BUS+FIRST<=pos<=0xEF74A2}
            check(len(selected)==7 and selected<=seen,"Missing Guard draws")
            lines = (opening_fit.SLOT,)+(("",) if custom else ())+("with your life.",)
            page = mc.combined.LetteredPage(lines,(),glyphs=batch.FONT)
            tick = mc.opening_english.verify_tiles((folder/"guard.bin").read_bytes(),page,
                    (9,0,5) if custom else (5,5),slots=9,starts=(0,9,10) if custom else (0,5),
                    name_ink={(x,y) for x,y in ink if y<16})
            check(tick==wait+12,"Stale guard capture")
        start = ((16 if custom else 11) if changed else (13 if custom else 9))
        reply = mc.combined.LetteredPage(("Good luck.","I'm sure you guys'll be","fine."),(),glyphs=batch.FONT)
        tick = mc.opening_english.verify_tiles((folder/"page29.bin").read_bytes(),reply,
                (4,8,2),slots=9,starts=(start,start+4,start+12))
        check(tick==wait+12,"Stale reply")
    check(history[0]==history[1],"Changed events, grants or return")
    return dict(wait=[wait-2,wait],close=14202,capture=tick,pixels=len(ink))


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    cursor_map(trial)
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  routes={k:verify_field(root,k,parent,trial) for k in ROUTES},
                  mesen={k:verify_room(root,k,parent,trial) for k in CASES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=mc.verify_marker_log(root/"markers",trial[5]))
    (root/"guard.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>Guard Monika</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>War camp · line 61185</h1><p>Commands on the left, live-name trial on the right. '
           'Look at the top window. Both versions keep the reply below.</p>']
    def compare(title,src,dst,picture):
        out.append(f"<h2>{escape(title)}</h2>")
        for key in (src,dst):
            path = Path(root)/key/(picture+".png")
            check(path.is_file(),"Missing capture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{escape(key)} {picture}"> ')
    compare("Julian · Snes9x · controller only · frame 26965","julian-base","julian","61192")
    out.append("<p>The upper window reads “Guard Monika with your life.” The two extra draws "
               "delay the start of the input wait by two frames. Both close on frame 26971.</p>")
    compare("After camp · frame 27800","julian-base","julian","after")
    out.append("<h1>Mesen · assisted name checks</h1><p>A redirected interaction in Katarina’s room "
               "runs the supply grant and the original name lookup. The edited names temporarily "
               "set the active character to Monika and supply Japanese characters. "
               "Each shot is 12 frames after the pause begins.</p>")
    compare("Default name · three bytes","default-base","default-trial","page29")
    compare("Edited third character · original length","renamed-base","renamed-trial","page29")
    compare("Eight characters · same three-byte prefix","custom-base","custom-trial","page29")
    (r.WORK/"camp-guard-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-guard-",dir=r.WORK))
    parent = command_preview.builds()[1]
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
