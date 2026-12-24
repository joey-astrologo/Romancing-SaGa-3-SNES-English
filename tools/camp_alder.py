"""Monika reassures Julian and the party sets off from camp, event 854."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from html import escape
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import batch, camp_continued as prev, camp_guard as guard, camp_spruce as spruce
from . import camp_next as nxt, cartridge, field_dialogue as field, latest, name_entry, spruce_build
from . import multibank as mb, multibank_check as mc, regression as r, relocation
from . import return_check, selector, windows
from .remaster import check

START,END = 0x2F8800,0x2F88B7
PIECES = ((0x2375FF,57),(0x2376A3,61),(0x23CD3C,65))
MASKS = (0x2378E3,0x23C212,0x23C315)
VWF = 0x6A311
TEXT = ("You got me here safely.","I trust you,","If we did it once,","we can do it again!","Let's go!")
DEFAULT = bytes.fromhex("a6a982ae")


def assemble(actor,limit,*,expanded=False):
    code = bytearray(spruce.assemble(0xEF883B,limit,expanded=expanded))
    pc = code.index(bytes.fromhex("ad22d5 c93b88 d0"))
    check(code[pc+8:pc+14]==bytes.fromhex("ad25d5c9")+(limit&65535).to_bytes(2,"little") and
          code[pc+14]==0xD0 and code[pc+7]==code[pc+15]+8,"Changed guard")
    base = 0x450000 if expanded else guard.CODE+mb.BUS
    target = base+pc+16
    code[pc:pc+16] = code[pc+8:pc+15]+bytes([code[pc+7]])+code[pc:pc+3]+bytes.fromhex("5cff75e3 ea")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Actor={actor&65535}","-D",f"Limit={limit&65535}",
                        "-D",f"Monika={target}","-o","name.o",r.ROOT/"asm/camp_alder.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        data = (root/"name.bin").read_bytes()
    start = PIECES[0][0]
    split = [(pos,data[pos-start:pos-start+n]) for pos,n in PIECES]
    check(len(data)==PIECES[-1][0]-start+PIECES[-1][1] and
          all(not any(data[pos-start+n:nextpos-start]) for (pos,n),(nextpos,_) in zip(PIECES,PIECES[1:])),
          "Unexpected name code size")
    return bytes(code),split


def parts():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        en = {n:json.loads(v) for n,v in db.execute("SELECT line,en_cells FROM messages WHERE line in (61327,61343,61350)")}
    check(en[61327]==["I sense your worry, ","*pause","*newline",
           "but I have no doubts about my safety under your protection. ","*pause","*newline",
           "You've already brought me here in one piece.","*pause"]
          and en[61343][2]=="And if we did it once, we can do it again!" and
          en[61350][-1]=="C'mon! We've not a moment to lose!","Changed Steam source")
    def row(i):
        text = TEXT[i]
        return list(cartridge.encode_blocks(text,(batch.width(text)+15)//16,batch.FONT))
    def paced(blocks,positions,count):
        for i in positions:
            blocks.insert(i,prev.SKIP)
        check(len(blocks)<=count,"Too many draws")
        return b"".join(blocks)+prev.SKIP*(count-len(blocks))
    return [(0x3C2A32,0x3C2A3D,b"".join(row(0)+[b"\x24"]+row(1)+[b"\x24"])),
            (0x3C2A3F,0x3C2A40,prev.SKIP),
            (0x3C2A55,0x3C2A64,paced(row(2)+[b"\x24"]+row(3),(),15)),
            (0x3C2A6E,0x3C2A74,paced(row(4),(1,4),6))]


def compile_event(rom):
    body,pc,changes = bytearray(),spruce.START,[]
    for a,b,data in spruce.parts(rom)+parts():
        extra = 4 if a==0x3C2A32 else 0
        check(pc<=a<b<=spruce.END and len(windows.decode(rom,a,b))+extra==len(list(return_check.dispatches(data))),
              "Wrong speech duration")
        body.extend(rom[pc:a])
        changes.append(dict(offset=f"{a:06X}",stop=f"{b:06X}",relative=len(body),payload=data.hex(),extra=extra,padding=0))
        body.extend(data)
        pc = b
    body.extend(rom[pc:spruce.END])
    info = dict(start="EF8800",end=f"{mb.BUS+START+len(body):06X}",size=len(body))
    moved,bits = return_check.mapping(rom,0x854,changes,info)
    return bytes(body),changes,moved,bits,info


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or spruce_build.build()
    check(audit.get("spruce")==61311 and "spruce_age_parent" in audit and
          r.sha(base)==audit["sha256"] and base[START:END]==bytes.fromhex(original["854"]["copy"]),
          "Expected Spruce")
    blob,changes,moved,added,info = compile_event(rom)
    end = START+len(blob)
    check(len(blob)<=1536 and base[END:end]==b"\xff"*(end-END) and
          (END,START+1536) in nxt.free_ranges(base,rows) and base[START:0x2F886F]==blob[:0x6F],"Occupied 854 area")
    actor = moved[0xFC2A3F]
    code,split = assemble(actor,end)
    old = spruce.assemble(0xEF883B,END)
    check(base[guard.CODE:guard.CODE+len(code)]==old and base[0x3D1480:0x3D1488]==DEFAULT+b"P"*4,
          "Changed guard or Julian name")
    mask = guard.name_window.default_masks("Julian.",batch.FONT,3)
    split.extend((pos,mask[64*i:64*i+64]) for i,pos in enumerate(MASKS))
    check(all(base[pos:pos+len(data)]==b"\xff"*len(data) for pos,data in split),"Occupied name space")
    check(base[VWF:VWF+8]==bytes.fromhex("90 09 a9 1c 00 4c 87 a2") and batch.CODES["."]==16,
          "Changed keyboard invitation")
    updated = [(n,a,end if n==0x854 else b) for n,a,b in rows]
    bits = markers|added
    check(len(markers&added)==11,"Changed earlier question markers")
    normal,extra = nxt.bitmaps(bits)
    check(normal==base[mb.BITMAP:mb.TABLE],"Changed main bitmap")
    planned = [(START,blob),(guard.CODE,code),(mb.TABLE,selector.encode(updated)),
               (VWF,bytes.fromhex("5c3ccde3")),(nxt.BITMAP,extra),*split]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = split.copy()
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            spans.append((pos,image[pos:end if pos==START else pos+entry["size"]]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    report = deepcopy(audit)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    report["events"]["854"] = info
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["overflow_used"][2] = len(blob)
    report["scripts"] += end-END
    report["passages"] += 3
    report["by_bank"]["EF"] += len(bits-markers)
    report.update(alder=61327,alder_parent=audit["sha256"],markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in nxt.free_ranges(image,updated)])
    events = dict(original)
    events["854"] = dict(original["854"],copy=blob.hex(),alder=dict(lines=[61327,61343,61350],parts=changes,
                         actor=actor,wait=moved[0xFC2A40],reply=moved[0xFC2A64],hurry=moved[0xFC2A6A]))
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    before = {k:v for k,v in events.items() if k!="854"}
    mapping = spruce.linden.cursor_map((rom,image,report,before,*rest))
    event = events["854"]
    mapping["854"],bits = return_check.mapping(rom,0x854,event["alder"]["parts"],report["events"]["854"])
    check(bits<=trial[5] and image[START:START+report["events"]["854"]["size"]]==bytes.fromhex(event["copy"]),
          "Changed exchange")
    return mapping


PULSES = {"julian-pulse":(27100,27144),"julian-slow":(27110,27155)}
ROUTES = (*guard.ROUTES,*PULSES)


def extra(label):
    shots = spruce.extra(label.split('-')[0])
    if label in PULSES:
        for key in ("name","reply"):
            del shots[next(i for i,k in shots.items() if k==key)]
        a,b = PULSES[label]
        shots[a] = "name"
        shots[b] = "once"
        shots[b+36] = "hurry"
    elif label.startswith("julian"):
        lag = label.endswith("late")
        shots[27135 if lag else 27120] = "once"
        shots[27191 if lag else 27161] = "hurry"
    return shots


def worker(label,library):
    standard = field.press
    def press(frame,hero):
        if 27084<=frame<27230:
            return field.core.A if frame in PULSES[label] else None
        return standard(frame,hero)
    with patch.object(field,"press",press):
        field.worker("julian",Path(library),extra(label))


def capture(root,label,cart,control=False):
    if label in PULSES:
        folder = root/(label+("-base" if control else ""))
        folder.mkdir()
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            rom = Path(tmp)/"test.sfc"
            rom.write_bytes(cart[1])
            with (folder/"run.log").open("w") as out:
                subprocess.run([sys.executable,"-B","-m","tools.camp_alder","--worker",label,str(r.CORES/"snes9x_libretro.dylib")],cwd=tmp,
                               env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),stdout=out,
                               stderr=subprocess.STDOUT,check=True,timeout=180)
            check(rom.read_bytes()==cart[1],"Cartridge changed")
            for f in [*rom.parent.glob("*.png"),rom.parent/"core.json",rom.parent/"trace.tsv"]:
                f.rename(folder/f.name)
        (folder/"image.sha256").write_text(r.sha(cart[1])+"\n")
        print(folder.name,flush=True)
        return
    hero = label.split("-")[0]
    field.capture(root/(label+("-base" if control else "")),hero,cart[1],
                  extra=extra(label),defer=label.endswith("-late"))


CASES = {"default":DEFAULT,"custom":DEFAULT+bytes.fromhex("a982ae8c"),
         "renamed":bytes.fromhex("a6a988"),"latin":name_entry.encode("Luna"),"wide":name_entry.encode("WWWWWWWW")}


def replay(root,key,source,changed):
    folder = root/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    lookup = source[3]["854"]["alder"]["actor"]-2 if changed else 0xEF887A
    label = key.split("-")[0]
    name = guard.CASES.get(label,"")
    actor = CASES[label]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(source[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_alder.lua"),
                   RS_SHARED_SPRUCE=str(r.TEST/"camp_spruce.lua"),RS_JULIAN_PC=f"{lookup:06X}",
                   RS_JULIAN_NAME=actor.ljust(8,b"P").hex(),
                   RS_GUARD_PC="EF8839",RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "")
        if len(source[1])==0x800000:
            env["RS_SPRUCE_JUMP"]="437571"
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
            jobs.extend(pool.submit(capture,root,k,data,not changed) for k in ROUTES)
        for key in CASES:
            jobs.extend(pool.submit(replay,root,key+("-trial" if changed else "-base"),data,changed)
                        for data,changed in carts)
        for job in jobs:
            job.result()
    nxt.probes(root,trial)
    if controls:
        for label in (*ROUTES,*CASES):
            src = Path(controls)/(label+"-base")
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Spruce run")
            shutil.copytree(src,root/src.name)
    return verify(root,parent,trial)


def field_trace(folder,label,cart):
    hero = label.split("-")[0]
    check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong cartridge")
    data = json.loads((folder/"core.json").read_text())
    expected = {str(t):n for t,n in {**field.shots(hero),**extra(label)}.items()}
    check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected and
          data["state"].keys()==expected.keys() and data["frames"]==max(field.shots(hero))
          and all(v["hero"]==field.HEROES[hero][1] for v in data["state"].values()) and
          {p.stem for p in folder.glob("*.png")}==set(expected.values()),"Wrong route or captures")
    return field.parse(folder,hero)


def offsets(parent,trial):
    """Map every original command and identify the four extra draws before Julian."""
    old = spruce.cursor_map(parent)["854"]
    new = cursor_map(trial)["854"]
    check(old.keys()==new.keys(),"Changed command boundaries")
    moved = {f"{v:06X}":f"{new[k]:06X}" for k,v in old.items()}
    part = trial[3]["854"]["alder"]["parts"][2]
    added = [f"{0xEF886F+i:06X}" for i in return_check.dispatches(bytes.fromhex(part["payload"]))][10:]
    check(len(added)==4,"Expected four extra commands")
    return moved,added


def check_scene(old,new,key,label):
    from PIL import Image,ImageChops
    from . import grant_check,latin
    with Image.open(old) as a,Image.open(new) as b:
        diff = ImageChops.difference(a,b)
        check(diff.getbbox() is not None,"Missing dialogue edit")
    if label not in PULSES:
        # The old schedules press A while the longer questions are still printing.
        # These captures are intermediate states. Check the visible completed rows
        # at the actual waits with the single-press schedules below.
        return
    lines,x,y = {"name":((*TEXT[:2],"Julian."),96,47),
                 "once":(TEXT[2:4],96,143),"hurry":((TEXT[4],),128,145)}[key]
    ink = {(x0+x,y0+y+16*i) for i,line in enumerate(lines)
           for x0,y0 in latin.compose(line,batch.FONT)[0]}
    pix = grant_check.foreground(new)
    actual = {(u,v) for u in range(96,240) for v in range(y if key!="hurry" else y-16,
              y+(32 if key=="hurry" else 48)) if pix[v*256+u]}
    check(actual==ink,f"Changed {key} foreground on {label}")


def verify_field(root,label,parent,trial):
    from itertools import groupby
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,label,cart) for path,cart in ((old,parent),(new,trial)))
    moved,added = offsets(parent,trial)
    check(before.keys()==after.keys() and after[max(after)][:2]==field.FINISH[hero],"Changed destination")
    def translated(row):
        if row[0]=="854" and row[4] in moved:
            check(row[5]=="88B7","Wrong 854 source limit")
            return (*row[:4],moved[row[4]],"892C",row[6])
        return row
    check(all(translated(row)==after[i] for i,row in before.items() if hero!="julian" or i<=27070),
          f"Changed early route for {label}")
    info = dict(frames=len(after),screens=len(list(new.glob("*.png"))))
    if hero=="julian":
        # Keep event ID, map, coordinates, cursor, limit and active flag. Collapse
        # repeated samples during printing or input waits, never a change of state.
        a = [v for v,_ in groupby(translated(row) for row in before.values())]
        b = [v for v,_ in groupby(after.values())]
        check([v[4] for v in b if v[4] in added]==added and
              a==[v for v in b if v[4] not in added],"Different field states on "+label)
        def span(data,pc):
            ticks = [i for i,v in data.items() if v[4]==pc]
            check(ticks and ticks==list(range(ticks[0],ticks[-1]+1)),"Changed pause sequence")
            return ticks[0],ticks[-1]+1
        start1,end1 = span(after,"EF88AF")
        start2,end2 = span(after,"EF8905")
        wait1,wait2 = span(before,"EF887D"),span(before,"EF88A1")
        check(start1==27094 and after[end1][4]=="EF88B0" and after[end2][4]=="EF8906","Wrong response")
        if label in PULSES:
            frame1,frame2 = PULSES[label]
            check(wait1[1]==end1==frame1+1 and wait2[1]==end2==frame2+1 and
                  frame1-start1>=3 and frame2-start2>=3,"Missed eligible button")
            check(span(before,"EF88B7")==span(after,"EF892C"),"Changed 854 pop")
        else:
            check((end1,start2,end2)==(27121,27151,27181),"Changed repeated button schedule")
        source_pop = span(before,"EF88B7")[0]
        return_tick = span(after,"EF892C")[0]
        shift = {"julian":61,"julian-late":31}.get(label,0)
        check(return_tick-source_pop==shift,"Changed 854 exit delay")
        # Under standard held input one more frame elapses at the map switch
        # while the party is still at the old coordinates. Check all subsequent
        # samples with that one frame of phase difference included.
        check(all(row==before[tick-shift-int(label=="julian" and tick>=27354)]
                  for tick,row in after.items() if tick>return_tick),"Changed post-camp progression")
        info.update(spruce=[wait1,wait2],alder=[(start1,end1),(start2,end2)],
                    returned=return_tick,
                    arrival=[next(t for t,v in data.items() if t>27000 and v[0]=="B3E") for data in (before,after)])
    for f in old.glob("*.png"):
        if hero=="julian" and f.stem in ("name","once","hurry","reply"):
            check_scene(f,new/f.name,f.stem,label)
        else:
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+str(f))
    return info


def check_tiles(folder,key,rom):
    from . import font,opening_fit
    actor = CASES[key]
    names = {"latin":"Luna.","wide":"WWWWWWWW.","default":"Julian."}
    ink = {(i*14+x,y) for i,glyph in enumerate(actor) for x,y in font.glyph(rom,glyph)} if key not in names else None
    count = {"default":4,"wide":5,"latin":2,"custom":7,"renamed":3}[key]
    intro = mc.combined.LetteredPage((*TEXT[:2],names.get(key,opening_fit.SLOT)),(),glyphs=batch.FONT)
    response = mc.combined.LetteredPage(TEXT[2:4],(),glyphs=batch.FONT)
    head = mc.opening_english.verify_tiles((folder/"page31.bin").read_bytes(),intro,(8,4,count),name_ink=ink)
    reply = mc.opening_english.verify_tiles((folder/"page32.bin").read_bytes(),response,(6,7))
    check(head==14420+len(actor) and reply==14600,"Stale Julian capture")


def verify_actor(trace,key,changed):
    name = CASES[key]
    stamp = 14405 if changed else 14401
    saved = "EF88AC 892C" if changed else "EF887C 88B7"
    end = f"{0xD56D+len(name):04X}"
    wanted = name.hex().upper()
    check([(i,k,v) for i,k,v in trace if k in ("player","restoreplayer")]==[
          (stamp,"player","00 "+name.ljust(8,b"P").hex().upper()),
          (stamp+len(name)+2,"restoreplayer","07 8791A99650505050")],"Wrong Julian player or restore")
    tag = "defaultname" if key=="default" and changed else ("keyboard" if key in ("wide","latin") else "kananame")
    actual = [(i,k,v[:-16]+v[-16:][:len(wanted)]) for i,k,v in trace
              if k in ("julianbuffer","julianresume","defaultname","kananame","keyboard")]
    expected = [(stamp+1,"julianbuffer",f"7ED56D {end} 02 {saved} {wanted}")]
    for i in range(1,len(name)+1):
        expected.extend([(stamp+i,tag,f"{0x7ED56D+i:06X} {end} 02 {saved} {wanted}")]*
                        (15 if tag=="kananame" else 1))
    expected.append((stamp+len(name)+2,"julianresume",f"{saved} 01 {saved} {wanted}"))
    check(actual==expected,"Unexpected Julian renderer, name, duration or return")


def verify_calls(old,new,parent,trial,key):
    source,target = [[line.split() for line in (folder/"calls.tsv").read_text().splitlines()] for folder in (old,new)]
    moved,added = offsets(parent,trial)
    check([b[3] for b in target if b[3] in added]==added and len(source)+4==len(target),
          "Wrong extra draws")
    for a,b in zip(source,(row for row in target if row[3] not in added)):
        if a[2]=="854" and a[3] in moved:
            check(a[4]=="88B7","Wrong original 854 limit")
            a[3:5] = [moved[a[3]],"892C"]
        if 14401<=int(a[0])<14562:
            a[0] = str(int(a[0])+4)
        if 14391<=int(a[0])<=14846:
            a,b = a[:12],b[:12]
        check(a==b,"Changed Mesen execution at "+a[0])
    for tick,pc in ((14405,"EF88AA"),(14408+len(CASES[key]),"EF88AF"),(14562,"EF88B0"),
                    (14588,"EF8905"),(14761,"EF892C"),(14762,"ED6A83")):
        check(any(int(row[0])==tick and row[3]==pc and row[2]=="854" and row[6:8]==["ED6A83","6A92"]
                  for row in target),"Changed 854 timing at "+pc)
    return len(target)


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    history = []
    monika = key if key in guard.CASES else "default"
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        check({f.name for f in folder.glob("*.bin")}=={f"page{i}.bin" for i in range(1,33)},
              "Missing or extra room snapshots")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete room replay")
        verify_actor(trace,key,changed)
        limit = "892C" if changed else "88B7"
        spruce.name_log([(i,k,v.replace("EF883B "+limit,"EF883B 88B7")) for i,k,v in trace],monika,True)
        spruce.verify_tiles(folder,monika,trial[0])
        branch = "854 EF 8800 "+limit
        check([(i,k,v) for i,k,v in trace if k in ("jump","selected") or k=="event" and 13809<=i<=14227]==
              [(13809,"event","853 EF 7414 7665"),(14227,"jump","00 C0"),(14227,"selected","854"),
               (14227,"event",branch)],"Changed event branch")
        history.append([(i,k,v) for i,k,v in trace if k in ("event","initial","earned","before","after") and v!=branch])
        _,seen = mc.observe(folder,cart[1],cart[5],escort_scroll=True,escort_cursor=0xED64BF)
        if changed:
            check(trial[5]-parent[5]<=seen,"Missing translated draws")
    check(history[0]==history[1],"Changed grants or event order")
    records = verify_calls(old,new,parent,trial,key)
    check_tiles(new,key,trial[0])
    for f in old.glob("*.bin"):
        if f.name not in ("page31.bin","page32.bin"):
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(lookup=14405,wait=14408+len(CASES[key]),resume=14562,records=records)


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
                  routes={k:verify_field(root,k,parent,trial) for k in ROUTES},
                  mesen={k:verify_room(root,k,parent,trial) for k in CASES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra_hits,pattern=nxt.verify_probe(root/"pattern",nxt.test_bits()))
    (root/"alder.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    from base64 import b64encode
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Leaving camp</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption,a{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Leaving camp</h1><p>Monika reassures Julian. The party sets off for Podorui. '
           'These paired Snes9x screenshots use matching controller inputs from power-on. '
           'A advances the two replies on frames 27,100 and 27,144. The last window closes automatically.</p>',
           '<p><a href="#edited">See the edited names</a></p>']
    def pair(title,old,new,file):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,label in (("Spruce",old),("Alder",new)):
            data = (Path(root)/label/file).read_bytes()
            data = b64encode(spruce.tile_png(data) if file.endswith(".bin") else data).decode()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{data}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    for key,title in (("name","Monika’s reply · 27,100"),("once","The promise · 27,144"),("hurry","Departure · 27,180")):
        pair(title,"julian-pulse-base","julian-pulse",key+".png")
    out.append('<h2 id="edited">Assisted Mesen checks</h2><p>The room fixture selects Julian’s branch and '
               'temporarily supplies the name during lookup. These views decode the 108 video memory tiles in a '
               'fixed palette. Alder adds a period to default and Latin names. Native edits keep their own glyphs.</p>')
    for key,label in (("default","Julian"),("latin","Luna"),("wide","Eight wide Latin letters"),
                      ("renamed","Three native characters"),("custom","Eight native characters")):
        pair(label,key+"-base",key+"-trial","page31.bin")
    (r.WORK/"camp-alder-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--pulses",action="store_true",help="Test both wait boundaries with single-frame A presses")
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-alder-",dir=r.WORK))
    parent = spruce_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    if args.pulses:
        from . import camp_alder_pulses
        result["pulses"] = {k:camp_alder_pulses.probe(root,k,cart[1],recheck=bool(args.recheck))
                            for k,cart in (("spruce",parent),("alder",trial))}
    gallery(root)
    print(root,result)


if __name__=="__main__":
    if sys.argv[1:2]==["--worker"]:
        worker(sys.argv[2],sys.argv[3])
    else:
        main()
