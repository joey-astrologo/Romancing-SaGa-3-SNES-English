"""Tighten the spaces on both sides of live names in the war camp."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from html import escape
import json
import os
import subprocess
from pathlib import Path
import tempfile

from . import batch, birch_build, camp_birch as birch, camp_willow as willow, camp_advance as hello
from . import camp_continued as prev, camp_grove as grove, camp_north as north
from . import camp_request as escort, camp_guard as guard, camp_next as nxt
from . import cartridge, field_dialogue as field, font, latest, latin, multibank as mb
from . import multibank_check as mc, name_window, regression as r, relocation, selector
from .remaster import check

LINE = ("Surely the four of you are capable","of guarding")
START,END = 0x2D5FBF,0x2D6A92


def name_ink(comma):
    """Use one more pixel between letters in the three fixed name blocks."""
    pixels = set()
    x = 1 if comma else 5
    for i,c in enumerate("Monika," if comma else "Monika"):
        ink,step = latin.letter(c,batch.FONT)
        pixels.update((u+x,v) for u,v in ink)
        x += step+(i<5)
    return pixels


def masks(comma):
    data = bytearray(font.tiles(name_ink(comma),3,limit=14))
    for i in range(1,len(data),2):
        data[i] &= data[i-1]
    return b"".join(data[16*i:16*i+16] for col in range(6) for i in (col,col+6))


def blocks(line,count,*,padding=False):
    """Clip one space at the left edge to preserve the encoded byte count."""
    row = list(cartridge.encode_blocks(line,count,batch.FONT,limit=14))
    if padding:
        space = 0x80+tuple(batch.FONT).index(" ")
        advance = latin.letter(" ",batch.FONT)[1]
        row[0] = bytes([0x50+advance,space])+row[0][1:]
    return row


def layout(event):
    """Yield the physical addresses and independent block boundaries before and after the edit."""
    for key,old,size in (("grove",grove.TEXT[2],4),("north",north.TEXT[4],5),("escort",escort.TEXT[3],6)):
        pos = event[key]["actor"]-mb.BUS+(0 if key=="escort" else 3)
        yield key,pos,blocks(old,size),blocks(old.lstrip(),size,padding=True)
    old = blocks(prev.TEXT[3],12)+[b"\x24"]+blocks(prev.TEXT[4],4)
    new = blocks(LINE[0],12,padding=True)+[b"\x24"]+blocks(LINE[1],4)
    yield "request",event["request"]["actor"]-mb.BUS-2-sum(map(len,old)),old,new


def moves(event):
    moved = {}
    for key,pos,old,new in layout(event):
        left = right = pos+mb.BUS
        for a,b in zip(old,new):
            moved[left] = right
            left += len(a)
            right += len(b)
        check(len(old)==len(new) and left==right,"Changed size or timing "+key)
    return moved


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or birch_build.build()
    check(audit.get("birch")==61003 and r.sha(base)==audit["sha256"] and "birch_battle_parent" in audit,"Expected Birch")
    events = dict(original)
    event = events["852"] = deepcopy(original["852"])
    check(bytes.fromhex(event["copy"])==base[START:END],"Changed event 852")
    edits = []
    for key,pos,old,new in layout(event):
        before,after = b"".join(old),b"".join(new)
        check(base[pos:pos+len(before)]==before,"Changed original words "+key)
        edits.append((pos,after))
    for pos,comma in ((hello.MASKS,True),(escort.MASKS+320,False)):
        spelling = "Monika," if comma else "Monika"
        check(base[pos:pos+192]==name_window.default_masks(spelling,batch.FONT,3),"Changed name masks")
        edits.append((pos,masks(comma)))
    moved = moves(event)
    check(sum(pc+1 in markers for pc in moved)==31,"Expected 31 Latin blocks and one line break")
    bits = {moved.get(p-1,p-1)+1 for p in markers}
    normal,extra = nxt.bitmaps(bits)
    check(len(bits)==len(markers) and extra==base[nxt.BITMAP:nxt.BITMAP+512],"Changed marker count")
    edits.append((mb.BITMAP,normal))
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,edits,pilot)
    event["copy"] = image[START:END].hex()
    for key,_,_,_ in layout(event):
        item = event[key]
        pos = START+item["relative"]
        body = bytes.fromhex(item["body"])
        check(base[pos:pos+len(body)]==body,"Changed original text")
        item["body"] = image[pos:pos+len(body)].hex()
    spans = []
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            spans.append((pos,image[pos:pos+entry["size"]]))
    report = deepcopy(audit)
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    report["directory"] = selector.verify(rom,image,rows,table=mb.TABLE)
    report.update(aspen=[60876,60918,60937,61071],aspen_parent=r.sha(base))
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,rows,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    before = dict(events)
    event = before["852"] = deepcopy(events["852"])
    staged = bytearray(image)
    for key,pos,old,new in layout(event):
        data = b"".join(old)
        check(image[pos:pos+len(data)]==b"".join(new),"Changed camp words")
        staged[pos:pos+len(data)] = data
        item = event[key]
        start = START+item["relative"]
        item["body"] = staged[start:start+len(bytes.fromhex(item["body"]))].hex()
    event["copy"] = staged[START:END].hex()
    mapping = birch.cursor_map((rom,staged,report,before,*rest))
    shifted = moves(event)
    mapping["852"] = {k:shifted.get(v,v) for k,v in mapping["852"].items()}
    return mapping


capture = birch.capture
field_trace = birch.field_trace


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
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_aspen.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC="EF7487",RS_GUARD_WAIT="EF74EB",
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
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Birch run")
            shutil.copytree(src,root/src.name)
    return verify(root,parent,trial)


FIELD_ROWS = {
    "greeting":(0,"hello"),"news":(0,"hello"),"risk":(2,"grove"),"question":(0,"grove"),
    "sinon":(0,"grove"),"warning":(2,"north"),"stay":(0,"north"),
    "following":(2,"escort"),"podorui":(2,"escort"),"vampires":(2,"escort"),
    "agree":(3,"willow"),"brother":(3,"willow"),"thirst":(0,"birch"),"prepare":(0,"birch"),
    "escort":(2,"request"),"61089":(2,"request"),
}
ROOM_ROWS = {1:(0,"hello"),4:(2,"grove"),5:(0,"grove"),10:(2,"north"),12:(2,"escort"),
             15:(3,"willow"),17:(0,"birch"),18:(0,"birch"),24:(2,"request")}
SUFFIX = dict(grove=grove.TEXT[2],north=north.TEXT[4],escort=escort.TEXT[3],
              willow=willow.TEXT[3],birch=birch.TEXT[0],hello="")


def ink(line,offset=0):
    return {(x+offset,y) for x,y in latin.compose(line,batch.FONT)[0]}


def expected_rows(tag,changed,old,top,length):
    if tag=="request":
        first,last = LINE if changed else prev.TEXT[3:]
        if length:
            actor = {(x,y) for x,y in escort.native_row(old,top+16) if x>=64}
            check(actor,"Missing edited name")
        else:
            actor = ink("Monika.",64)
        return [ink(first),ink(last)|actor]
    comma = tag!="escort"
    if length:
        offset = (112 if length==8 else 48) if not comma else (128 if length==8 else 64)
        actor = escort.native_row(old,top,offset)
    else:
        offset = 48
        actor = name_ink(comma) if changed else ink("Monika," if comma else "Monika")
    text = SUFFIX[tag]
    if changed:
        text = text.lstrip()
    return [actor | (ink(text,offset) if text else set())]


def check_pixels(old,new,start,tag,*,room=False,length=0):
    from PIL import Image,ImageChops
    top = (111 if room else 15)+16*start
    width = 224
    for changed,path in enumerate((old,new)):
        rows = expected_rows(tag,changed,old,top,length)
        for i,expected in enumerate(rows):
            check(escort.native_row(path,top+16*i)==expected,"Wrong visible letters "+str(path))
        if not room:
            continue
        data = path.with_suffix(".bin").read_bytes()
        check(len(data)==2+4*56*18,"Wrong snapshot dimensions")
        for i,pixels in enumerate(rows):
            expected = font.tiles(pixels,14,limit=14)
            base = 2+(start+i)*56*18
            for j in range(56):
                pos = base+j*18
                check(data[pos+2:pos+18]==expected[j*16:j*16+16],f"Changed tile {path}, {i}, {j}")
        if not changed:
            before = data
        else:
            a = 2+start*56*18
            b = a+len(rows)*56*18
            check(data[:a]==before[:a] and data[b:]==before[b:] and
                  all(data[p:p+2]==before[p:p+2] for p in range(a,b,18)),"Changed tile map "+str(path))
    with Image.open(old) as a,Image.open(new) as b:
        diff = ImageChops.difference(a,b)
        # Restrict the pixel comparison to the full dialogue area in this fixture.
        if room:
            diff.paste((0,0,0),(0,0,256,109))
        if not length or tag in ("grove","north","escort","request"):
            check(diff.getbbox() is not None,"Missing spacing edit")
        diff.paste((0,0,0),(16,top,16+width,top+16*len(rows)))
        check(diff.getbbox() is None,"Changed neighboring pixels "+str(new))


def verify_field(root,label,parent,trial):
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    moved = moves(trial[3]["852"])
    check(before.keys()==after.keys() and after[max(after)][:2]==field.FINISH[hero],"Changed field destination")
    for t,row in before.items():
        pc = int(row[4],16)
        dest = moved.get(pc,pc) if row[5]=="6A92" else pc
        check(after[t]==row[:4]+(f"{dest:06X}",)+row[5:],f"Changed {label} at {t}")
    for path in old.glob("*.png"):
        target = new/path.name
        if path.stem in FIELD_ROWS:
            check_pixels(path,target,*FIELD_ROWS[path.stem])
        else:
            check(path.read_bytes()==target.read_bytes(),"Unexpected change "+str(path))
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),checked=len(FIELD_ROWS))


def verify_names(trace,key,cart):
    """Match the four address-dependent lookups and both custom punctuation paths."""
    name = (guard.CASES[key] or guard.DEFAULT.hex()).upper()
    length = len(name)//2
    end = 0xD56D+length
    bold = key=="default"
    for slot,tick in (("grove",8444),("north",9729),("escort",10077),("request",12783)):
        resume = cart[3]["852"][slot]["actor"]
        expected = []
        def add(t,tag,pc,limit,depth):
            value = f"{slot} {pc:06X} {limit:04X} {depth:02X} {resume:06X} 6A92 {name}"
            expected.append((t,"request-"+tag,value))
        add(tick,"buffer",0x7ED56D,end,1)
        if not bold and slot in ("grove","north"):
            resume += 2
        for i in range(length):
            if bold and slot=="request" and i==2:
                resume += 1
            for _ in range(1 if bold else 15):
                add(tick+i,"bold" if bold else "native",0x7ED56E+i,end,1)
        add(tick+1+length,"return",resume,0x6A92,0)
        seen = [(t,k,v) for t,k,v in trace if k.startswith("request-") and v.startswith(slot+" ")]
        check(len(seen)==len(expected) and all(a[:2]==b[:2] and a[2].startswith(b[2])
              for a,b in zip(seen,expected)),"Wrong expansion, renderer or return for "+slot)


def verify_records(old,new,parent,trial):
    changes = moves(trial[3]["852"])
    counts = []
    for filename in ("calls.tsv","windows.tsv"):
        rows = [[line.split() for line in (folder/filename).read_text().splitlines()] for folder in (old,new)]
        check(len(rows[0])==len(rows[1]),"Changed dispatch count")
        for before,after in zip(*rows):
            pc = int(before[3],16)
            moved = changes.get(pc)
            if moved is None and pc-1 in changes and filename=="windows.tsv":
                moved = changes[pc-1]+1
            if moved is not None:
                before[3] = f"{moved:06X}"
                if filename=="windows.tsv":
                    check(int(before[4],16)==parent[1][pc-mb.BUS],"Stale block code")
                    before[4] = f"{trial[1][moved-mb.BUS]:02X}"
            check(before==after,f"Changed {filename} at frame {before[0]}")
        counts.append(len(rows[1]))
    return counts


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    length = len(guard.CASES[key])//2
    for folder,cart in ((old,parent),(new,trial)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        expected = {"guard.bin"} | {f"page{i}.bin" for i in range(1,36)}
        check({f.name for f in folder.glob("*.bin")}==expected,"Missing or extra room snapshots")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        verify_names(trace,key,cart)
        mc.transfer("deep852",folder,{f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in cart[4]})
        _,seen = mc.observe(folder,cart[1],cart[5],escort_scroll=True,escort_cursor=0xED64BF)
        prev.loanne.verify_place(folder,(*cart[:5],cart[5]-{0xED64BF}),True)
        targets = moves(cart[3]["852"])
        cursors = targets.keys() if folder==old else targets.values()
        check(len({u+1 for u in cursors if u+1 in seen})==31,"Missed spacing draws")
    check(r.read_trace(old)==r.read_trace(new),"Changed names, inventory or scene timings")
    records = verify_records(old,new,parent,trial)
    for i,(row,tag) in ROOM_ROWS.items():
        check_pixels(old/f"page{i}.png",new/f"page{i}.png",row,tag,room=True,length=length)
    for f in old.glob("*.bin"):
        if f.stem not in {f"page{i}" for i in ROOM_ROWS}:
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(records=records,checked=len(ROOM_ROWS))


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
    (root/"aspen.json").write_text(json.dumps(result,indent=2)+"\n")
    return result



PANELS = ((4,"A warning from Loanne","risk",4),(10,"Mikhail’s reply","warning",10),
          (13,"The escort request","following",12),(26,"Guarding Monika","escort",24))


def gallery(root):
    from base64 import b64encode
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Monika at the war camp</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption,a{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Monika at the war camp</h1><p>On Mikhail’s route, the gaps around Monika’s name are now '
           'four to six pixels wide. The first four pairs use the same controller inputs from power-on.</p>',
           '<p><a href="#edited">See the edited names</a></p>']
    def pair(title,old,new,page):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,label in (("Birch",old),("Aspen",new)):
            path = Path(root)/label/(page+".png")
            check(path.is_file(),"Missing capture")
            data = b64encode(path.read_bytes()).decode()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{data}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    for number,title,shot,_ in PANELS:
        pair(f"{number} · {title}","mikhail-base","mikhail",shot)
    out.append('<h2 id="edited">Edited names</h2><p>These assisted checks in Katarina’s room '
               'substitute native characters when the game looks up Monika. Each pair uses the same edited name.</p>')
    for key,label in (("renamed","Three-byte edit"),("custom","Eight-byte edit")):
        for number,title,_,page in PANELS:
            pair(f"{label} · {title}",key+"-base",key+"-trial",f"page{page}")
    (r.WORK/"camp-aspen-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-aspen-",dir=r.WORK))
    parent = birch_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
