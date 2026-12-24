"""Translate the war-camp messenger speech while retaining the place lookup."""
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

from . import batch, camp_guard as guard, camp_trial as camp, cartridge, field_dialogue as field
from . import latest, multibank as mb, multibank_check as mc, name_window, player_names
from . import regression as r, relocation, return_check, selector, storage
from .remaster import check

HOOK,STUB,CODE,MASKS = 0x3A5B21,0x3A5B00,0x215E00,0x215F00
FIRST,STOP,END = 0x2D69F6,0x2D6A14,0x2D6A3A
PLACE = bytes.fromhex("3b08")
SPELLING = bytes.fromhex("ac82e598")
LINES = ("Once Loanne has been secured, I will send","a messenger.","I trust you'll not fail me.")


def assemble(limit):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nplace.o\n")
        subprocess.run(["wla-65816","-D",f"Limit={limit&65535}","-o","place.o",
                        r.ROOT/"asm/camp_loanne.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","place.bin"],cwd=root,check=True)
        code = (root/"place.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Loanne routine overlaps mask data")
    return code


def compile_page(rom,base,audit):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute(
            "SELECT ja_cells,en_cells FROM messages WHERE line=61108").fetchone())
        name,offset,raw = db.execute(
            "SELECT archive_en,offset,raw FROM slots WHERE category='places' AND slot=8").fetchone()
        free = storage.runs(rom,storage.reserved(db,rom,audit))
    check(any(a<=CODE and b>=MASKS+256 for a,b in free) and
          base[CODE:MASKS+256]==rom[CODE:MASKS+256],"Occupied Loanne space")
    check(ja[:2]==["*place $08",";ロアーヌ"] and en[1]=="*place $08" and
          en[3]=="*newline" and en[5:]==["*pause","",""] and name=="Loanne" and
          en[0]+name+en[2]==" ".join(LINES[:2]) and en[4]==LINES[2],"Changed Steam source")
    check(base[offset:offset+10]==raw==SPELLING+b"P"*6,"Changed location spelling")
    check(base[STUB:STUB+4]==rom[STUB:STUB+4]==b"\xff"*4 and base[HOOK-7:HOOK+2]==bytes.fromhex("d01c ad1fd5 c9fc d06d") and
          base[FIRST-2:STOP+4]==bytes.fromhex("4f40")+rom[0x3C282C:0x3C284A]+bytes.fromhex("2c 4f0d 2a")
          and base[FIRST:FIRST+2]==PLACE,"Changed place command, renderer or control")
    check([batch.width(line) for line in LINES]==[224,69,131],"Changed speech layout")
    rows = [list(cartridge.encode_blocks(text,n,batch.FONT,limit=14))
            for text,n in zip(LINES,(14,5,9))]
    # Precompose the first 64 pixels using the complete row. The following
    # marker repeats the straddling 'e', retaining the normal outline.
    masks = name_window.default_masks(LINES[0],batch.FONT,14)[:256]
    body = PLACE+b"".join(rows[0][4:]+rows[1])+b"\x24"+b"".join(rows[2])
    check(len(list(return_check.dispatches(body[2:])))==25,"Unexpected timing change")
    return body,masks


def build(parent=None):
    """Keep 852 in ED and move the last event, 8F2, into spare E1 script space."""
    rom,base,audit,original,rows,markers = parent or player_names.build()
    check(audit.get("guard")==61185 and r.sha(base)==audit["sha256"],"Wrong Names base")
    body,masks = compile_page(rom,base,audit)
    growth = len(body)-(STOP-FIRST)
    code = assemble(END+growth)
    report = deepcopy(audit)
    first = int(audit["events"]["852"]["start"],16)-mb.BUS
    tail,last = (int(audit["events"]["8F2"][k],16)-mb.BUS for k in ("start","end"))
    dest = mb.POOLS[0]+audit["used"][0]
    check(first==0x2D65F5 and last==mb.POOLS[1]+audit["used"][1] and
          dest+last-tail<=mb.POOLS[0]+mb.SIZE and last<=tail+growth<=mb.POOLS[1]+mb.SIZE
          and base[dest:dest+last-tail]==b"\xff"*(last-tail) and
          base[last:tail+growth]==b"\xff"*(tail+growth-last),"No room for camp growth")
    def move(pos):
        if tail<=pos<last:
            return dest+pos-tail
        return pos+growth if STOP<=pos<tail else pos
    updated = []
    shifted = []
    for n,a,b in rows:
        key = f"{n:03X}"
        c,d = move(a),move(b-1)+1
        if n==0x852:
            check((a,b)==(first,END) and d==END+growth,"Wrong event bounds")
        else:
            check(d-c==b-a,"Split event")
        updated.append((n,c,d))
        if c!=a:
            shifted.append(key)
        report["events"][key] = dict(start=f"{mb.BUS+c:06X}",end=f"{mb.BUS+d:06X}",size=d-c)
    bits = {move(p-mb.BUS-1)+mb.BUS+1 for p in markers}
    added = {FIRST+mb.BUS+3+i for i in return_check.dispatches(body[2:]) if body[i+2]!=0x24}
    check(len(added)==24 and not bits&added and len(bits)==len(markers),"Wrong Loanne marker set")
    bits.update(added)
    stub = b"\x5c"+(mb.BUS+CODE).to_bytes(3,"little")
    planned = [(HOOK,b"\xd0"+(STUB-HOOK-2).to_bytes(1,"little",signed=True)),(STUB,stub),
               (CODE,code),(MASKS,masks),
               (FIRST,body+base[STOP:tail]),(dest,base[tail:last]),(mb.BITMAP,mb.bitmap(bits)),
               (mb.TABLE,selector.encode(updated))]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(STUB,stub),(CODE,code),(MASKS,masks),(first,image[first:tail+growth]),(dest,base[tail:last])]
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER and not first<=pos<last:
            spans.append((pos,image[pos:pos+entry["size"]]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for k in ("sha256","checksum","changed_bytes","spans"):
        report[k] = delta[k]
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[first:END] and
          all(p.get("relative",0)<FIRST-first for p in event["passages"]),"Changed camp layout")
    event["copy"] = image[first:END+growth].hex()
    event["place"] = dict(line=61108,relative=FIRST-first,body=body.hex(),lines=LINES)
    for n,a,b in updated:
        old = events.get(f"{n:03X}",{})
        if "copy" in old:
            check(image[a:b]==bytes.fromhex(old["copy"]),"Misplaced event")
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["used"][0] += last-tail
    report["used"][1] += growth-(last-tail)
    report["by_bank"] = {f"{p>>16:02X}":sum(1 for addr in bits if addr>>16==p>>16)
                         for p in [base+mb.BUS for base in mb.POOLS]}
    report["scripts"] += growth
    report["passages"] += 1
    report.update(loanne=61108,loanne_parent=audit["sha256"],loanne_shifted=shifted,markers=len(bits))
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Loanne IPS failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    """Reuse the ordinary speech map after the preserved 3B08 instruction."""
    rom,image,report,events,*rest = trial
    info = deepcopy(events["852"])
    body = bytes.fromhex(info["place"]["body"])
    check(body[:2]==PLACE and image[FIRST:FIRST+len(body)]==body,"Missing live place")
    info["passages"].append(dict(offset="3C282E",stop="3C284A",payload=body[2:].hex()))
    return guard.cursor_map((rom,image,report,{**events,"852":info},*rest))


def run_variant(root,parent,trial):
    """Compare the candidate to Names through the same field and room inputs."""
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(2) as pool:
        for data,tag in ((parent,"-base"),(trial,"-trial")):
            jobs = []
            for label in guard.ROUTES:
                hero = label.split("-")[0]
                path = root/(label+("-base" if tag=="-base" else ""))
                jobs.append(pool.submit(field.capture,path,hero,data[1],extra=camp.extra(hero),
                                        defer=label.endswith("-late")))
            for key in guard.CASES:
                jobs.append(pool.submit(guard.replay,root,key+tag,data,True))
            for job in jobs:
                job.result()
    mc.selector_probe.sweep(root/"selector",r.MESEN,trial[0],trial[1],trial[4],mb.TABLE)
    mc.marker_probe(root/"markers",trial[1],trial[5])
    return verify(root,parent,trial)


def relocated(parent,trial):
    """Pair dispatch boundaries and script limits, including the move to E1."""
    before,after = guard.cursor_map(parent),cursor_map(trial)
    result = {}
    for key in ["852",*trial[2]["loanne_shifted"]]:
        a,b = (cart[2]["events"][key]["end"][2:] for cart in (parent,trial))
        check(before[key].keys()==after[key].keys(),"Different script boundaries in "+key)
        # Polls may land between opcodes. Outside the edit every byte is
        # unchanged, so the displacement within each interval is exact.
        start,end = (int(parent[2]["events"][key][k],16) for k in ("start","end"))
        new = trial[2]["events"][key]
        low,high = (int(new[k],16) for k in ("start","end"))
        for old in range(start,end+1):
            if FIRST+mb.BUS<=old<STOP+mb.BUS:
                continue
            delta = high-end if old>=STOP+mb.BUS else low-start
            result[(f"{old:06X}",a)] = (f"{old+delta:06X}",b)
        for pc,old in before[key].items():
            address = (f"{old:06X}",a)
            mapped = (f"{after[key][pc]:06X}",b)
            check(result.setdefault(address,mapped)==mapped,"Script displacement mismatch")
    return result


def verify_field(root,key,parent,trial,positions):
    from PIL import Image,ImageChops
    hero = key.split("-")[0]
    old,new = root/(key+"-base"),root/key
    before,after = (camp.observe(folder,hero,cart[1]) for folder,cart in ((old,parent),(new,trial)))
    camp.compare_traces(before,after,positions)
    wait = camp.PAUSE[hero]+49
    for trace,pc in ((before,"ED6A14"),(after,"ED6A6C")):
        check(trace[wait-31][4]=="ED69F6" and trace[wait-30][4:6]==("7ED56D","D571") and
              trace[wait-26][4]=="7ED571" and trace[wait-25][4]=="ED69F8" and
              [t for t,row in trace.items() if row[4]==pc]==list(range(wait,wait+28)) and
              int(trace[wait+28][4],16)==int(pc,16)+1 and
              trace[max(trace)][:2]==field.FINISH[hero],"Changed field timing in "+key)
    for path in old.glob("*.png"):
        if path.name!="cleared.png":
            check(path.read_bytes()==(new/path.name).read_bytes(),"Changed "+str(path))
    item = dict(line=61108,width=14,height=4,rows=[dict(text=s) for s in LINES])
    ink = camp.compatibility.find_ink(new/"cleared.png","snes9x",item)
    check(ink[:2]==(16,15),"Wrong field position")
    with Image.open(old/"cleared.png") as src, Image.open(new/"cleared.png") as dst:
        diff = ImageChops.difference(src,dst)
        check(diff.getbbox() is not None,"Missing translation")
        diff.paste((0,0,0),(16,15,240,79))
        check(diff.getbbox() is None,"Changed adjacent pixels")
    return dict(frames=len(after),pictures=len(list(new.glob("*.png"))),ink=ink,
                start=wait-31,wait=wait,resume=wait+28)


def verify_place(folder,cart,changed):
    steps,seen = mc.observe(folder,cart[1],cart[5])
    wait = 0xED6A6C if changed else 0xED6A14
    i = next(i for i,row in enumerate(steps) if row[1]==mb.BUS+FIRST)
    expected = [(13483,mb.BUS+FIRST,0x3B)]+[(13484+j,0x7ED56D+j,b) for j,b in enumerate(SPELLING)]
    check([step[:3] for step in steps[i:i+5]]==expected and steps[i+5][:2]==(13489,0xED69F8),
          "Changed Loanne expansion or return")
    check(steps[i][-2:]==("0000","00") and
          all(row[3:8]==("852","00","40","01","040E") for row in steps[i:i+33]),
          "Changed messenger window")
    check([row[:3] for row in steps[i+30:i+33]]==[(13514,wait,0x2C),(13662,wait+1,0x4F),
                                                (13679,wait+3,0x2A)],"Changed pause, animation or close")
    records = list(mc.linked_check.records(folder))
    name = [row[:8] for row in records if 13484<=row[0]<=13488]
    end = 0x6A92 if changed else 0x6A3A
    check(name==[(13484+j,"step" if j<4 else "pop",0x852,0x7ED56D+j,0xD571,1,0xED69F8,end)
                 for j in range(5)],"Wrong saved place cursor or depth")
    stock = [line for line in (folder/"stock.tsv").read_text().splitlines()
             if 13484<=int(line.split()[0])<=13487]
    check(stock==([] if changed else [f"{13484+j} {0x7ED56E+j:06X}" for j in range(4)]),
          "Wrong renderer for location")
    if changed:
        active = {p for p in seen if 0xED69F8<p<wait}
        check(len(active)==24,"Missing messenger markers")
        page = mc.combined.LetteredPage(LINES,(),glyphs=batch.FONT)
        tick = mc.opening_english.verify_tiles((folder/"page27.bin").read_bytes(),page,(14,5,9),
                                              slots=14,height=4,starts=(2,16,21))
        check(tick==13526,"Stale Loanne tiles")
        mc.longer_check.verify_ink(folder/"page27.png",dict(line=61108,height=4),page,16,111,14)
    return records


def verify_room(root,key,parent,trial,positions):
    old,new = root/(key+"-base"),root/(key+"-trial")
    histories = []
    records = []
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Missing grant")
        histories.append([(t,k,v.split()[0] if k=="event" else v) for t,k,v in trace])
        guard.verify_name_log(trace,key,True)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        records.append(verify_place(folder,cart,changed))
    check(histories[0]==histories[1],"Changed events, names or supplies")
    check(len(records[0])==len(records[1]),"Different room instruction count")
    for a,b in zip(*records):
        check(a[:3]==b[:3] and a[5]==b[5],"Changed room timing or call depth")
        for offset in (3,6):
            pair = (f"{a[offset]:06X}",f"{a[offset+1]:04X}")
            expected = positions.get(pair,pair)
            check((f"{b[offset]:06X}",f"{b[offset+1]:04X}")==expected,
                  f"Wrong current or saved cursor at {a[0]}")
    for file in ("page26.bin","guard.bin","page29.bin"):
        check((old/file).read_bytes()==(new/file).read_bytes(),"Changed adjacent speech "+file)
    return dict(instructions=len(records[1]),start=13483,wait=13514,resume=13662,close=13679)


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),
          "Wrong comparison images")
    positions = relocated(parent,trial)
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  routes={k:verify_field(root,k,parent,trial,positions) for k in guard.ROUTES},
                  mesen={k:verify_room(root,k,parent,trial,positions) for k in guard.CASES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=mc.verify_marker_log(root/"markers",trial[5]))
    (root/"loanne.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    out = ['<!doctype html><meta charset="utf-8"><title>Loanne · war camp</title>',
           '<style>body{max-width:1050px;background:#171f25;color:#efe8cf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f4cc87}p{line-height:1.55}</style>',
           '<h1>The messenger from Loanne · line 61108</h1>'
           '<p>Names on the left, the English page on the right. The first row uses all 224 pixels. '
           'The game wraps automatically after “send” and keeps the Steam break after “messenger.”</p>'
           '<p>These Snes9x routes start from power-on and use controller inputs only.</p>']
    def compare(title,left,right,page):
        out.append(f"<h2>{escape(title)}</h2>")
        for label in (left,right):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing picture")
            url = escape(os.path.relpath(path,r.WORK))
            out.append(f'<img src="{url}" alt="{escape(label)} {page}"> ')
    for hero in ("julian","khalid","mikhail"):
        compare(f"{hero.title()} · frame {camp.PAUSE[hero]+66}",hero+"-base",hero,"cleared")
    compare("The following scene · Julian · frame 26965","julian-base","julian","61192")
    out.append("<p>For the Mesen test, an interaction in Katarina’s room starts the camp event. "
               "The game puts the window below the characters here. The same tiles fit in both positions.</p>")
    compare("Mesen · assisted replay · frame 13526","default-base","default-trial","page27")
    (r.WORK/"camp-loanne-review.html").write_text("\n".join(out)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-loanne-",dir=r.WORK))
    parent = player_names.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
