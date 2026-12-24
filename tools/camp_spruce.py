"""Julian's question about protecting Lady Monika on the 852 → 853 → 854 branch."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from html import escape
import json
import os
import shutil
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from . import batch, camp_continued as prev, camp_guard as guard, camp_linden as linden
from . import camp_next as nxt, cartridge, field_dialogue as field, latest, linden_build
from . import multibank as mb, multibank_check as mc, regression as r, relocation
from . import return_check, selector, windows
from .remaster import check

START,FIRST,NAME,STOP,END = 0x3C29F4,0x3C2A0C,0x3C2A15,0x3C2A23,0x3C2A7A
DEST = 0x2F8800
QUESTION = ("Can we protect Lady","on our own?")


def assemble(resume,limit,*,expanded=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f"Resume={resume&65535}","-D",f"Limit={limit&65535}",*(["-D","Expanded=1"] if expanded else []),
                        "-o","name.o",r.ROOT/"asm/camp_spruce.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(109<len(code)<=(256 if expanded else guard.MASKS-guard.CODE),"Camp routine overlaps mask data")
    return code


def parts(rom):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        ja,en = (json.loads(v) for v in db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=61311").fetchone())
    check(ja==["オレ達だけで、","*newline","*NPCname $06",";モニカ","様を","*newline","守りきれるか‥‥","*pause"]
          and en[:3]==["Can the few of us really shield Lady ","*NPCname $06"," from harm?"] and en[3]=="*pause",
          "Changed question")
    check(rom[NAME:NAME+2]==guard.COMMAND and rom[STOP:STOP+2]==b"\x2c\x2a","Changed Monika lookup")
    head = b"".join(cartridge.encode_blocks(QUESTION[0],7,batch.FONT))+b"\x24"
    # Match the two original honorific glyphs before advancing to the third row.
    # Moving these skips after the text changes the Snes9x polling schedule.
    tail = prev.SKIP*2+b"\x24"+b"".join(cartridge.encode_blocks(QUESTION[1],4,batch.FONT))+prev.SKIP*4
    return [(FIRST,NAME,head),(NAME+2,STOP,tail)]


def compile_event(rom):
    body,pc,changes = bytearray(),START,[]
    for a,b,data in parts(rom):
        check(pc<=a<b<=END and len(windows.decode(rom,a,b))==len(list(return_check.dispatches(data))),
              "Wrong speech duration")
        body.extend(rom[pc:a])
        changes.append(dict(offset=f"{a:06X}",stop=f"{b:06X}",relative=len(body),payload=data.hex()))
        body.extend(data)
        pc = b
    body.extend(rom[pc:END])
    info = dict(start=f"{mb.BUS+DEST:06X}",end=f"{mb.BUS+DEST+len(body):06X}",size=len(body))
    moved,bits = return_check.mapping(rom,0x854,changes,info)
    return bytes(body),changes,moved,bits,info


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or linden_build.build()
    check(audit.get("linden")==61177 and "linden_battle_parent" in audit and
          r.sha(base)==audit["sha256"] and base[START:END]==rom[START:END],"Expected Linden")
    blob,changes,moved,added,info = compile_event(rom)
    end = DEST+len(blob)
    check(0<len(blob)<=256 and base[DEST:end]==b"\xff"*len(blob) and
          (DEST,DEST+1536) in nxt.free_ranges(base,rows),"Occupied 854 area")
    resume = moved[NAME+2+mb.BUS]
    code = assemble(resume,end)
    old = guard.assemble(0xEF74D1,0x2F7665)
    check(base[0x21A940:0x21AA00]==linden.aspen.masks(True),"Changed 852 greeting masks")
    check(base[guard.MASKS:guard.MASKS+192]==guard.name_window.default_masks(" Monika",batch.FONT,3)
          and base[0x3D14B0:0x3D14B8]==guard.DEFAULT+b"P"*5,"Changed default Monika")
    check(base[guard.CODE:guard.CODE+len(code)]==old+b"\xff"*(len(code)-len(old)),
          "Changed name guard or occupied extension")
    endtable = mb.TABLE+len(rows)*selector.ROW.size
    oldlookup = mb.assemble("indexed",len(rows))
    lookup = mb.assemble("indexed",len(rows)+1)
    check(len(rows)==52 and base[mb.TABLE:endtable]==selector.encode(rows)
          and endtable+7<=mb.CODE and base[endtable:endtable+7]==b"\xff"*7
          and len(lookup)==len(oldlookup) and base[selector.CODE:selector.CODE+len(lookup)]==oldlookup
          and base[mb.INDEX:mb.INDEX+384]==mb.index_rows(rows),"Changed directory or occupied extension")
    updated = rows+[(0x854,DEST,end)]
    bits = markers|added
    normal,extra = nxt.bitmaps(bits)
    check(not markers&added and normal==base[mb.BITMAP:mb.TABLE],"Changed main bitmap")
    planned = [(DEST,blob),(guard.CODE,code),(mb.TABLE,selector.encode(updated)),(mb.INDEX,mb.index_rows(updated)),
               (selector.CODE,lookup),(nxt.BITMAP,extra)]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = [(DEST,blob)]
    sizes = dict((pos,len(data)) for pos,data in planned)
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            spans.append((pos,image[pos:pos+sizes.get(pos,entry["size"])]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    report = deepcopy(audit)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    report["events"]["854"] = info
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    report["overflow_used"][2] = len(blob)
    report["scripts"] += len(blob)
    report["passages"] += 1
    report["by_bank"]["EF"] += len(added)
    report.update(spruce=61311,spruce_parent=audit["sha256"],markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in nxt.free_ranges(image,updated)])
    events = dict(original)
    events["854"] = dict(original["854"],copy=blob.hex(),question=dict(line=61311,parts=changes,resume=resume,
                         wait=moved[STOP+mb.BUS],guard=len(code)))
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Camp patch failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,report,events,*rest = trial
    before = {k:v for k,v in events.items() if k!="854"}
    mapping = linden.cursor_map((rom,image,report,before,*rest))
    event = events["854"]
    mapping["854"],bits = return_check.mapping(rom,0x854,event["question"]["parts"],report["events"]["854"])
    check(bits<=trial[5] and image[DEST:DEST+report["events"]["854"]["size"]]==bytes.fromhex(event["copy"]),
          "Changed question")
    return mapping


def extra(hero):
    shots = linden.extra(hero)
    if hero=="julian":
        shots[27049] = "protect"
    return shots


def capture(root,label,cart,control=False):
    hero = label.split("-")[0]
    field.capture(root/(label+("-base" if control else "")),hero,cart[1],
                  extra=extra(hero),defer=label.endswith("-late"))


def replay(root,key,source,changed,*,press=None):
    folder = root/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    lookup = source[3]["854"]["question"]["resume"]-2 if changed else NAME+mb.BUS
    name = guard.CASES[key.split("-")[0]]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(source[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_spruce.lua"),
                   RS_GUARD_PC=f"{lookup:06X}",RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "")
        if len(source[1])==0x800000:
            env["RS_SPRUCE_JUMP"]="437571"
        if press is not None:
            env["RS_SPRUCE_PRESS"] = str(press)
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
        for label in (*guard.ROUTES,*guard.CASES):
            src = Path(controls)/(label+"-base")
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Mismatched cached Linden run")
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


class QuestionPage(mc.combined.LetteredPage):
    def ink(self,line):
        if line=="Monika":
            return {(x,y) for x,y in linden.aspen.name_ink(True) if x<42}
        return super().ink(line)


def page(name="Monika"):
    return QuestionPage((QUESTION[0],name,QUESTION[1]),(),glyphs=batch.FONT)


def check_panel(old,new):
    from PIL import Image,ImageChops
    mc.longer_check.verify_ink(new,dict(line=61311,height=3),page(),96,135,9)
    with Image.open(old) as a,Image.open(new) as b:
        diff = ImageChops.difference(a,b)
        check(diff.getbbox() is not None,"Missing question")
        diff.paste((0,0,0),(96,135,240,183))
        check(diff.getbbox() is None,"Changed neighboring pixels")


def verify_field(root,label,parent,trial):
    hero = label.split("-")[0]
    old,new = root/(label+"-base"),root/label
    before,after = (field_trace(path,hero,cart) for path,cart in ((old,parent),(new,trial)))
    moved = cursor_map(trial)["854"]
    end = trial[2]["events"]["854"]["end"][2:]
    check(before.keys()==after.keys() and after[max(after)][:2]==field.FINISH[hero],"Changed field destination")
    for tick,row in before.items():
        pc = int(row[4],16)
        if row[0]=="854" and pc in moved:
            row = (*row[:4],f"{moved[pc]:06X}",end,row[6])
        check(after[tick]==row,f"Changed {label} at {tick}")
    if hero=="julian":
        check([(t,after[t][0],after[t][4]) for t in (26996,26997,27016,27017,27021,27061)]==
              [(26996,"853","EF7571"),(26997,"854","EF8800"),(27016,"854","EF8839"),
               (27017,"854","7ED56D"),(27021,"854","EF883B"),(27061,"854","EF8861")],
              "Changed Julian branch or name")
        check([t for t,v in after.items() if v[4:6]==("EF8860","88B7")]==list(range(27033,27061)),
              "Changed Julian input")
    for f in old.glob("*.png"):
        if f.stem=="protect":
            check_panel(f,new/f.name)
        else:
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+str(f))
    return dict(frames=len(after),screens=len(list(new.glob("*.png"))),wait=[27033,27061] if hero=="julian" else None)


def verify_tiles(folder,key,rom):
    from . import font,opening_fit
    name = bytes.fromhex(guard.CASES[key])
    trial = page(opening_fit.SLOT) if name else page()
    ink = {(14*i+x,y) for i,code in enumerate(name) for x,y in font.glyph(rom,code)}
    data = (folder/"page30.bin").read_bytes()
    blocks = (7,7 if len(name)==8 else 3,4)
    # Eight native glyphs occupy seven blocks and leave one unused atlas slot.
    starts = (0,7,15 if len(name)==8 else 10)
    tick = mc.opening_english.verify_tiles(data,trial,blocks,name_ink=ink,starts=starts)
    check(tick==14275+5*(key=="custom"),"Wrong question capture frame")


def name_log(trace,key,changed):
    """Validate this expansion at depth two, including a return to 854 rather than its caller."""
    name = guard.CASES[key].upper() or guard.DEFAULT.hex().upper()
    length = len(name)//2
    saved = "EF883B 88B7" if changed else "FC2A17 2A7A"
    source = "07 8791A99650505050"
    entered = "06 "+name+"50"*(8-length) if guard.CASES[key] else source
    check([(t,k,v) for t,k,v in trace if k in ("lookup","restored")]==
          [(14247,"lookup",entered),(14248,"restored",source)],"Changed lookup or restore")
    tag = "bold" if changed and key=="default" else "native"
    actual = [(i,k,v[:-16]+v[-16:][:len(name)]) for i,k,v in trace if k in ("buffer","native","bold","resumed")]
    end = f"{0xD56D+length:04X}"
    expected = [(14248,"buffer",f"7ED56D {end} 02 {saved} {name}")]
    for j in range(1,length+1):
        expected.extend([(14247+j,tag,f"{0x7ED56D+j:06X} {end} 02 {saved} {name}")]*
                        (15 if tag=="native" else 1))
    expected.append((14249+length,"resumed",f"{saved} 01 {saved} {name}"))
    check(actual==expected,"Changed name dispatches or saved return")


def verify_calls(old,new,key,trial):
    source,target = [[line.split() for line in (path/"calls.tsv").read_text().splitlines()] for path in (old,new)]
    check(len(source)==len(target),"Different dispatch count")
    mapping = cursor_map(trial)["854"]
    end = trial[2]["events"]["854"]["end"][2:]
    changed = []
    for a,b in zip(source,target):
        pc = int(a[3],16)
        if a[2]=="854" and pc in mapping:
            check(a[4]=="2A7A","Wrong source bounds")
            a[3:5] = [f"{mapping[pc]:06X}",end]
        if 14239<=int(a[0])<=14382:
            changed.append((int(b[0]),b[3]))
            check(b[2]=="854" and b[6:12]==["ED6A83","6A92","01","40","01","0309"],
                  "Wrong branch caller or question window")
            if key=="custom" and 14262<=int(a[0])<=14270:
                # The original two honorific glyphs cause an extra scroll with an eight-byte name.
                a[0] = str(int(a[0])-2)
            a,b = a[:12],b[:12]
        check(a==b,f"Changed surrounding dispatches at {a[0]}")
    check(changed[0]==(14239,"EF8818") and changed[-2:]==[(14263+5*(key=="custom"),"EF8860"),(14382,"EF8861")],
          "Changed start, wait or resume")
    check(any(a[:8]==["14761","pop","854","EF88B7","88B7","01","ED6A83","6A92"] for a in target)
          and any(a[:6]==["14762","step","854","ED6A83","6A92","00"] for a in target),
          "Lost original 852 return cursor")
    return len(target)


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    history = []
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        check({f.name for f in folder.glob("*.bin")}=={f"page{i}.bin" for i in range(1,33)},
              "Missing or extra room snapshots")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete grants")
        name_log(trace,key,changed)
        branch = "854 EF 8800 88B7" if changed else "854 FC 29F4 2A7A"
        check([(i,k,v) for i,k,v in trace if k in ("jump","selected") or k=="event" and 13809<=i<=14227]==
              [(13809,"event","853 EF 7414 7665"),(14227,"jump","00 C0"),(14227,"selected","854"),
               (14227,"event",branch)],"Changed event branch")
        history.append([(i,k,v) for i,k,v in trace if k not in ("native","bold","buffer","resumed") and v!=branch])
        _,seen = mc.observe(folder,cart[1],cart[5],escort_scroll=True,escort_cursor=0xED64BF)
        if changed:
            check(trial[5]-parent[5]<=seen,"Missing question draws")
    check(history[0]==history[1],"Changed grants, nested calls or names")
    records = verify_calls(old,new,key,trial)
    verify_tiles(new,key,trial[0])
    for f in old.glob("*.bin"):
        if f.name!="page30.bin":
            check(f.read_bytes()==(new/f.name).read_bytes(),"Changed "+f.name)
    return dict(wait=14263+5*(key=="custom"),resume=14382,records=records,
                original_wait=14263+7*(key=="custom"))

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
    (root/"spruce.json").write_text(json.dumps(result,indent=2)+"\n")
    return result




def tile_png(data):
    """Display the recorded 18 by 6 tile patterns using a fixed four-color key."""
    from io import BytesIO
    from PIL import Image
    check(len(data)==1946,"Wrong 854 page size")
    image = Image.new("RGB",(144,48))
    colors = ((48,47,44),(15,15,14),(67,65,60),(255,255,255))
    for index in range(108):
        tile = data[index*18+4:index*18+20]
        for y in range(8):
            a,b = tile[2*y:2*y+2]
            for x in range(8):
                value = (a>>(7-x)&1)+2*(b>>(7-x)&1)
                image.putpixel((8*(index%18)+x,8*(index//18)+y),colors[value])
    with BytesIO() as buf:
        image.save(buf,format="PNG")
        return buf.getvalue()


def gallery(root):
    from base64 import b64encode
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Julian’s question</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption,a{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Julian’s question</h1><p>Julian wonders if the party can protect Lady Monika. '
           'Each pair follows the same controller inputs in Snes9x from power-on. '
           'The two routes differ in how long Julian waits before advancing the following reply.</p>',
           '<p><a href="#edited">See the edited names</a></p>']
    def pair(title,old,new,tile=False):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,label in (("Linden",old),("Spruce",new)):
            path = Path(root)/label/("page30.bin" if tile else "protect.png")
            data = b64encode(tile_png(path.read_bytes()) if tile else path.read_bytes()).decode()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{data}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    pair("Julian · Frame 27,049","julian-base","julian")
    pair("Delayed input · Frame 27,049","julian-late-base","julian-late")
    out.append('<h2 id="edited">Assisted Mesen checks</h2><p>The room fixture places most of the window '
               'below the visible screen. These views decode all 108 recorded video memory tiles in a fixed palette. '
               'The two edited names use temporary substitutions during lookup. The eight-byte name causes '
               'the original Japanese question to scroll. Spruce keeps all three rows visible in video memory.</p>')
    for key,label in (("default","Default name"),("renamed","Three-byte edit"),("custom","Eight-byte edit")):
        pair(label,key+"-base",key+"-trial",True)
    (r.WORK/"camp-spruce-review.html").write_text("\n".join(out)+"\n</html>\n")

def probe_presses(root,parent,trial,*,recheck=False):
    """Try an extra one-frame A pulse during each frame of the avoided scroll."""
    result = {}
    for press in (14268,14269):
        folder = root/f"early{press}"
        pairs = (("custom-base",parent,False),("custom-trial",trial,True))
        if not recheck:
            folder.mkdir()
            with ThreadPoolExecutor(2) as pool:
                jobs = [pool.submit(replay,folder,label,cart,changed,press=press) for label,cart,changed in pairs]
                for job in jobs:
                    job.result()
        for label,_,_ in pairs:
            trace = r.read_trace(folder/label)
            check([t for t,k,v in trace if k=="early" and v=="A"]==[press],"Missing input probe")
            check((root/label/"calls.tsv").read_bytes()==(folder/label/"calls.tsv").read_bytes(),
                  "A pulse changed the dialogue schedule")
        result[press] = verify_room(folder,"custom",parent,trial)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--presses",action="store_true",help="Also test one-frame A inputs during the omitted scroll")
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-spruce-",dir=r.WORK))
    parent = linden_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    if args.presses:
        result["pulses"] = probe_presses(root,parent,trial,recheck=bool(args.recheck))
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
