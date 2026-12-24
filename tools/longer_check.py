"""Replay the longer Steam passages with the Japanese window sizes and close commands."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import batch, cartridge, combined, linked_check, opening_english, opening_relocation as move
from . import regression as r, relocation, return_check, sfc, window_batch, window_check, windows
from .remaster import check

START = relocation.BUS+move.START


def sample(rom,events,english):
    """Exercise the actual bytes in the event copies, omitting unrelated scene actions."""
    blob = bytearray()
    pages = []
    spans = []
    for key,event in events.items():
        for item in event["passages"]:
            if "extra" not in item or "payload" not in item:
                continue
            first,stop = (int(item[k],16) for k in ("offset","stop"))
            end = stop+(3 if "wait" in item else 2)
            data = rom[first:end]
            if english:
                source = bytes.fromhex(event["copy"])
                pos = item["relative"]
                payload = bytes.fromhex(item["payload"])
                data = source[pos:pos+len(payload)+end-stop]
                tail = bytes([0x2B,item["wait"],0x2A]) if "wait" in item else b"\x2c\x2a"
                check(data==payload+tail,"Changed text or exit")
            setup = {9:b"\x4d",14:b"\x4f\x1d",7:b"\x4f\x1b"}[item["width"]]
            if not item["implicit"]:
                setup += bytes([0x28+item["slot"]])
            if item["line"]==61192:
                setup = rom[first-8:first-4]  # Explicitly placed template A3.
            blob.extend(setup)
            begin = START+len(blob)
            blob.extend(data)
            limit = START+len(blob)
            wait = limit-(end-stop)
            pages.append((key,item,begin,wait,limit-1))
            spans.append((begin,wait))
    check(len(pages)==29,"Changed longer passage set")
    source = linked_check.Crew
    if english:
        args = (START,START+len(blob),spans)
        image,_ = window_check.install_trial(rom,source,bytes(blob),cartridge.assemble(script_ranges=args),
                                           batch.FONT,cartridge.span_table(*args))
    else:
        plan = relocation.event_edits(rom,source,move.CODE,move.START,bytes(blob))
        image,_ = relocation.apply(rom,plan,move.START+len(blob),event=source.EVENT,start=move.START)
    return image,pages


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = window_batch.scan(db,rom)
    events = report["events"]
    samples = {lang:sample(rom,events,lang=="en") for lang in ("jp","en")}
    return rom,events,samples,dict(trials(rom,events))


def capture_samples(root,builds,jobs):
    def run(lang):
        linked_check.replay(root,lang,builds[lang][0],fixture="longer",return_event=linked_check.Crew.EVENT)
    with ThreadPoolExecutor(min(2,jobs)) as pool:
        list(pool.map(run,builds))


def verify_page(jp,en,item,tick):
    """Check the rendered Bold tiles and the visible white pixels independently."""
    lines = tuple(row["text"] for row in item["rows"])
    page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
    blocks = tuple((batch.width(line)+15)//16 for line in lines)
    width,height = item["width"],item["height"]
    data = en.read_bytes()
    if width==7:
        # The last pair in each tile row belongs to the frame of the narrow window.
        original = jp.read_bytes()
        check(len(original)==len(data)==506 and max(blocks)<=6,"Wrong narrow window")
        rows = [data[pos:pos+252] for pos in (2,254)]
        for pos,row in zip((2,254),rows):
            check(row[-36:]==original[pos+216:pos+252],"Changed narrow border")
        data = data[:2]+b"".join(row[:-36] for row in rows)
        width = 6
    actual = opening_english.verify_tiles(data,page,blocks,slots=width,height=height)
    check(actual==tick,"Incorrect capture frame")
    origins = {(0,7):(96,127),(0,9):(72,119),(1,9):(64,111),(0,14):(16,119),(1,14):(16,111)}
    left,top = (96,151) if item["line"]==61192 else origins[item["slot"],item["width"]]
    verify_ink(en.with_suffix(".png"),item,page,left,top,width)


def verify_ink(path,item,page,left,top,width):
    from . import grant_check
    height = item["height"]
    pixels = grant_check.foreground(path)
    shown = {(x,y) for y in range(16*height) for x in range(16*width)
             if pixels[(top+y)*256+left+x]}
    ink = {(x,y+16*i) for i,line in enumerate(page.lines) for x,y in page.ink(line)}
    check(shown==ink,f"Changed visible text on line {item['line']}")


def verify(root,builds):
    observed = {}
    for lang,(image,pages) in builds.items():
        folder = root/lang
        calls = list(linked_check.records(folder))
        check(calls[-1][:2]==(12484,"done") and len(list(folder.glob("page*.bin")))==len(pages)
              and len(list(folder.glob("page*.png")))==len(pages),"Incomplete "+lang+" sample")
        steps = [row for row in calls if row[1]=="step"]
        results = []
        markers = set()
        for i,(key,item,a,b,c) in enumerate(pages,1):
            data = image[a-relocation.BUS:b-relocation.BUS]
            if lang=="en":
                offsets = list(return_check.dispatches(data))
                markers.update(a+offset+1 for offset in offsets if 0x50<=data[offset]<=0x5F)
            else:
                offsets = list(windows.decode(data,0,len(data)))
            rows = [row for row in steps if a<=row[3]<=c]
            addresses = [a]*int(item["implicit"])+[a+offset for offset in offsets]+[b,c]
            check([row[3] for row in rows]==addresses,f"Wrong dispatches for {key} line {item['line']}")
            start = rows[int(item["implicit"])]
            wait,close = rows[-2:]
            state = (64*item["slot"],1,item["width"]+256*item["height"])
            check(start[12:]==(0,0) and all(row[9:12]==state for row in rows[int(item["implicit"]):]),
                  "Changed window or initial cursor")
            check(wait[0]-start[0]==len(offsets),"Unexpected printing delay")
            if "wait" in item:
                duration = item["wait"] if lang=="en" else 32
                check(close[0]-wait[0]==2*duration+3,"Wrong timed wait")
            path = folder/f"page{i}.bin"
            check(int.from_bytes(path.read_bytes()[:2],"little")==wait[0]+12,"Wrong snapshot")
            if lang=="en":
                verify_page(root/"jp"/path.name,path,item,wait[0]+12)
            results.append((start[0],wait[0],close[0]))
        if lang=="en":
            check(return_check.routes(folder,markers,linked_check.Crew.EVENT)==([],0),"Wrong glyph routing")
        observed[lang] = results
    for (_,item,*_),jp,en in zip(builds["en"][1],observed["jp"],observed["en"]):
        check(en==(jp[0],jp[1]+item["extra"]+item["padding"],jp[2]),
              f"Changed appearance or close for line {item['line']}")
    return observed


def trials(rom,events):
    """Relocate the whole script for each affected event with all its English ranges."""
    from types import SimpleNamespace
    for n,_,a,b in sfc.event_ranges(rom):
        key = f"{n:03X}"
        event = events.get(key)
        if event and any("extra" in p and "payload" in p for p in event["passages"]):
            source = SimpleNamespace(EVENT=n,START=a,END=b,DIGEST=r.sha(rom[a:b]))
            image,_ = return_check.trial(rom,source,event)
            yield key,image


def references(root,builds,images):
    results = dict(images={n:r.sha(image) for n,image in images.items()},samples={})
    for lang,(image,pages) in builds.items():
        folder = root/lang
        tiles = b"".join((folder/f"page{i}.bin").read_bytes() for i in range(1,len(pages)+1))
        results["samples"][lang] = dict(image=r.sha(image),calls=r.sha((folder/"calls.tsv").read_bytes()),
                                        tiles=r.sha(tiles))
    return results


def gallery(root,pages,observed,scenes):
    from html import escape
    body = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Longer dialogue · Romancing SaGa 3</title><style>
body{max-width:1040px;margin:3em auto;padding:0 1em;background:#101819;color:#edf3ec;font:17px/1.55 system-ui}
h1,h2,strong{color:#ffdc97;line-height:1.15}p{max-width:75ch}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin:.5em 0}small,figcaption{color:#b9d6ca}
details{padding:.7em 0;border-top:1px solid #40524f}summary{cursor:pointer}summary span{color:#ffdc97}
button{background:#203634;color:#edf3ec;border:1px solid #56766a;padding:.5em .95em;font:inherit;cursor:pointer;border-radius:.4em}
@media(max-width:650px){section{grid-template-columns:1fr}body{margin:1.2em auto}}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · MESEN</small>
<h1>Longer dialogue in Bold</h1>
<p>All 29 passages retain the Steam wording. Each pair shows the original Japanese and the English text
in the same test room with the matching window size and slot. The backgrounds come from the test room.
Below each pair, the event captures show the passage in its full script. The castle runs at startup.
Other events start from the test room and can change maps. Both versions close on the same frame
with the recorded inputs.</p>
<p>Expand a line to compare the captures. The text may reveal plot details.</p>
<button onclick="document.querySelectorAll('details').forEach(d=>d.open=true)">Show all 29</button>
<button onclick="document.querySelectorAll('details').forEach(d=>d.open=false)">Collapse all</button>"""]
    for timed,title in ((True,"Timed windows"),(False,"Button prompts")):
        body.append(f"<h2>{title}</h2>")
        for i,((key,p,*_),jp,en) in enumerate(zip(pages,observed["jp"],observed["en"]),1):
            if ("wait" in p)!=timed:
                continue
            lines = " ".join(row["text"] for row in p["rows"])
            label = f'{key} · Steam {p["line"]}'
            body.append(f'<details><summary><span>{label}</span> · {escape(lines)}</summary><section>')
            for lang,name,t in (("jp","Japanese",jp),("en","English",en)):
                data = base64.b64encode((root/lang/f"page{i}.png").read_bytes()).decode()
                body.append(f'<figure><figcaption>{name} · frame {t[1]+12}</figcaption>'
                            f'<img alt="{label}, {name}" src="data:image/png;base64,{data}"></figure>')
            widths = " / ".join(str(row["pixels"]) for row in p["rows"])
            steps = en[1]-jp[1]
            unit = "frame" if steps==1 else "frames"
            body.append(f'</section><small>Row widths {widths} px · Window {16*p["width"]} px wide · '
                        f'{steps} extra {unit} before the wait · Both close on frame {en[2]}</small>')
            scene = scenes[key][str(p["line"])]
            body.append("<h3>Inside the event script</h3>")
            if p["line"] in OFFSCREEN:
                body.append("<p>In this test location the window crosses the screen edge in both languages. "
                            "The complete English tiles match in video memory. Check placement on the original map.</p>")
            if p["line"]==79830:
                body.append("<p>This scene takes one more frame to draw than the isolated example. "
                            "Both windows close on frame 8982.</p>")
            body.append("<section>")
            for lang,name in (("jp","Japanese"),("en","English")):
                name_on_disk = scene[lang+"_page"]
                path = root/(lang+key)/(name_on_disk+".png")
                tick = scene[lang]+(5 if key=="840" else 12)
                data = base64.b64encode(path.read_bytes()).decode()
                body.append(f'<figure><figcaption>{name} · frame {tick}</figcaption>'
                            f'<img alt="{label}, {name} scene" src="data:image/png;base64,{data}"></figure>')
            body.append("</section>")
            body.append("</details>")
    body.append("</body></html>")
    (r.WORK/"longer-review.html").write_text("\n".join(body),encoding="utf-8")


def scene_steps(folder,key):
    """840 runs at startup. The other scenes begin at the room interaction."""
    rows = []
    for row in (folder/"windows.tsv").read_text().splitlines():
        frame,event,kind,address,code,*state = row.split()
        if kind=="step" and (int(frame)<7861)==(key=="840"):
            rows.append((int(frame),int(address,16),int(code,16),event,*state))
    return rows


def scene_page(rows,item,english):
    if english:
        start = START+item["relative"]
        stop = start+len(bytes.fromhex(item["payload"]))
    else:
        start,stop = (relocation.BUS+int(item[k],16) for k in ("offset","stop"))
    pause = next((i for i,row in enumerate(rows) if row[1]==stop),None)
    check(pause is not None and 0<pause<len(rows)-1,"Missing pause or close")
    first = pause-1
    while first>0 and start<=rows[first-1][1]<stop and rows[first-1][6]=="01":
        first -= 1
    begin,wait,close = rows[first],rows[pause],rows[pause+1]
    check(begin[1]==start and begin[-2:]==("0000","00"),"Unexpected starting cursor")
    dims = f'{item["height"]:02X}{item["width"]:02X}'
    check(all(row[5:8]==(f'{64*item["slot"]:02X}',"01",dims) for row in rows[first:pause+2]),
          "Wrong slot or size")
    timed = "wait" in item
    check(wait[2]==(0x2B if timed else 0x2C) and close[1:3]==(stop+1+int(timed),0x2A),"Changed exit")
    if english:
        data = bytes.fromhex(item["payload"])
        check([row[1] for row in rows[first:pause]]==[start+i for i in return_check.dispatches(data)],
              "Missing English dispatch")
    # One frame in Robin's scene separates the fifth and sixth English draws.
    gaps = [a[0]+1 for a,b in zip(rows[first:pause],rows[first+1:pause+1]) if b[0]!=a[0]+1]
    expected = [8888] if english and item["line"]==79830 else []
    check(gaps==expected,"Unexpected draw interval")
    return begin[0],wait[0],close[0],begin[3]


# Test-room actors can put a window across the map boundary. These five
# require original-map checks even when the full tile data matches.
OFFSCREEN = {66873,63460,60185,61751,61876}
ORIGINS = {
    42461:(64,111),71042:(96,111),51245:(72,119),47074:(16,63),48606:(40,31),
    45937:(88,151),45965:(96,55),66431:(16,15),66490:(88,15),81971:(16,119),
    79295:(96,103),79305:(64,111),79830:(96,39),79917:(16,55),39513:(56,15),
    63464:(72,119),58455:(96,135),59437:(80,135),59526:(48,39),61192:(96,151),
    61288:(96,103),61709:(96,47),44444:(16,15),32449:(88,111),
}


def verify_scene(root,key,event):
    jp,en = (scene_steps(root/(lang+key),key) for lang in ("jp","en"))
    results = {}
    for item in event["passages"]:
        if "extra" not in item or "payload" not in item:
            continue
        before = scene_page(jp,item,False)
        after = scene_page(en,item,True)
        elapsed = item["extra"]+item["padding"]+int(item["line"]==79830)
        check(after==(before[0],before[1]+elapsed,*before[2:]),
              f"Changed {key} line {item['line']} timing or retained ID {before} {after}")
        result = dict(start=before[0],jp=before[1],en=after[1],close=after[2],retained=after[3])
        lines = tuple(row["text"] for row in item["rows"])
        page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
        if key=="840" or "wait" in item:
            for lang,tick in (("jp",before[1]),("en",after[1])):
                name = f"cue{tick+(5 if key=='840' else 12)}"
                check((root/(lang+key)/(name+".png")).exists(),"Missing early snapshot "+key)
                result[lang+"_page"] = name
        else:
            # In the room, placements meant for another map may go offscreen.
            # Compare all tile data, including any currently outside the viewport.
            for lang,tick in (("jp",before[1]),("en",after[1])):
                folder = root/(lang+key)
                matches = [f for f in folder.glob("page*.bin")
                           if int.from_bytes(f.read_bytes()[:2],"little")==tick+12]
                check(len(matches)==1 and matches[0].with_suffix(".png").exists(),"Missing scene snapshot")
                result[lang+"_page"] = matches[0].stem
            blocks = tuple((batch.width(line)+15)//16 for line in lines)
            data = (root/("en"+key)/(result["en_page"]+".bin")).read_bytes()
            opening_english.verify_tiles(data,page,blocks,slots=item["width"],height=item["height"],
                                         starts=(9,13,21) if item["line"]==61192 else None,
                                         transparent=item["line"]==39513)
        if item["line"] not in OFFSCREEN:
            path = root/("en"+key)/(result["en_page"]+".png")
            width = 6 if item["width"]==7 else item["width"]
            verify_ink(path,item,page,*ORIGINS[item["line"]],width)
        results[str(item["line"])] = result
    return results


def capture_scenes(root,rom,images,pins,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for key,image in images.items():
            # Stop after the last tested window, before a second interaction.
            last = max(item["close"] for item in pins[key].values())+12
            if key=="840":
                last = 3500  # Include the handoff to 841 at startup.
            for lang,data in (("jp",rom),("en",image)):
                tasks.append(pool.submit(linked_check.replay,root,lang+key,data,fixture="passages",
                                         return_event=int(key,16),last=last))
        for task in tasks:
            task.result()


def finish(root,events,builds,images,pins):
    observed = verify(root,builds)
    actual = references(root,builds,images)
    actual["scenes"] = {key:verify_scene(root,key,events[key]) for key in images}
    for lang in ("jp","en"):
        check((3474,"event","841 FC 0E99 0EA1") in r.read_trace(root/(lang+"840")),"Changed castle exit")
    check(actual==pins,"Changed longer dialogue replay")
    (root/"results.json").write_text(json.dumps(dict(passed=True,**actual),indent=2)+"\n")
    gallery(root,builds["en"][1],observed,actual["scenes"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=5)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="longer-"))
    print(root,flush=True)
    rom,events,builds,images = build()
    pins = json.loads((r.TEST/"longer.json").read_text())
    capture_samples(root,builds,args.jobs)
    capture_scenes(root,rom,images,pins["scenes"],args.jobs)
    finish(root,events,builds,images,pins)
    print("PASS 29 passages in 21 scripts and 44 replays. Open work/longer-review.html")


if __name__=="__main__":
    main()
