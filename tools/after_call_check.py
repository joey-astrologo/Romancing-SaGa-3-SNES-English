"""Check all sixteen outstanding Steam passages reached after event calls."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from html import escape
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace

from . import batch, combined, linked_check, longer_check, opening_english, regression as r
from . import return_check, sfc, window_batch
from .remaster import check

# In both Robin trials the original game enters 637 after finishing 636.
# Each temporary image replaces just one of the two events.
LAST = {"636":14940,"637":14940,"057":10074,"510":13854,"5F4":8814,
        "6E6":9714,"A16":10022,"54E":13494,"554":9534,"A22":8044}


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        events = window_batch.scan(db,rom)["events"]
    bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    images = {}
    for key in LAST:
        n = int(key,16)
        a,b = bounds[n]
        source = SimpleNamespace(EVENT=n,START=a,END=b,DIGEST=r.sha(rom[a:b]))
        images[key],_ = return_check.trial(rom,source,events[key])
    return rom,events,images


def capture(root,rom,images,jobs):
    tasks = []
    with ThreadPoolExecutor(jobs) as pool:
        for key,image in images.items():
            dest = 0x636 if key=="637" else int(key,16)
            for lang,data in (("jp",rom),("en",image)):
                if key=="637" and lang=="jp":
                    continue
                tasks.append(pool.submit(linked_check.replay,root,lang+key,data,fixture="follow",
                                         return_event=dest,last=LAST[key]))
        for task in tasks:
            task.result()


# Line, first draw, Japanese wait/pause, close, visible origin in the room fixture.
# A16 lies above the camera. Its complete text layer is checked separately.
PAGES = {
    "636": ((79835,8988,9010,9162,(80,95)),(79912,9742,9752,9882,(96,135)),
            (79928,10140,10154,10242,(96,39)),(80126,13507,13516,13662,(16,71))),
    "637": ((80215,14719,14733,14922,(96,71)),),
    "057": ((74999,9887,9915,10062,(16,111)),),
    "510": ((64550,13669,13683,13842,(120,159)),),
    "5F4": ((77735,8746,8755,8802,(72,119)),),
    "6E6": ((39447,9523,9561,9702,(16,15)),),
    "A16": ((31616,9954,9959,10010,None),),
}
# The interpreter sometimes leaves a frame between draws in the Robin scenes.
GAPS = {79835:(8999,9002,9009),79912:(9746,),79928:(10144,),80215:(14723,14732)}


def folder_for(root,key,lang):
    return root/(lang+("636" if key=="637" and lang=="jp" else key))


def check_steps(calls,image,item,english,start,stop,frames):
    from . import windows
    data = image[start-0xC00000:stop-0xC00000]
    if english:
        check(data==bytes.fromhex(item["payload"]),"Different English text in the image")
        addresses = [start+i for i in return_check.dispatches(data)]
    else:
        addresses = [start+pc for pc in windows.decode(data,0,len(data))]
    check(len(frames)==len(addresses),"Unexpected number of print steps")
    steps = [row for row in calls if row[1]=="step" and frames[0]<=row[0]<=frames[-1]]
    check([(row[0],row[3]) for row in steps]==list(zip(frames,addresses)),"Changed drawing path")
    check(steps[0][12:]==(0,0),"Speech started mid-window")
    expected = (item["slot"]*64,1,item["height"]*256+item["width"])
    check(all(row[9:12]==expected for row in steps),"Changed slot or window")
    return steps[0][2]


def check_exit(calls,image,stop,wait,close,key):
    # 637 pauses for input after a short delay. A16 closes automatically.
    want = [(wait,stop,0x2C),(close,stop+1,0x2A)]
    if key=="637":
        want = [(wait,stop,0x2B),(wait+35,stop+2,0x2C),(close,stop+3,0x2A)]
    elif key=="A16":
        check(close==wait+51,"Wrong timed close")
        want = [(wait,stop,0x2B),(close,stop+2,0x2A)]
    if key in ("637","A16"):
        check(image[stop-0xC00000+1]==(16 if key=="637" else 24),"Changed wait operand")
    actual = [(row[0],row[3],image[row[3]-0xC00000]) for row in calls
              if row[1]=="step" and wait<=row[0]<=close]
    check(actual==want,"Changed pause or close")
    return want[-2][0]+12


def verify_event(root,rom,key,event,image):
    from . import after_call_routes as routes
    n = int(key,16)
    a,b = next((a,b) for number,_,a,b in sfc.event_ranges(rom) if number==n)
    here = longer_check.START
    limit = here+len(bytes.fromhex(event["copy"]))
    items = [p for p in event["passages"] if "payload" in p]
    moved,_ = return_check.mapping(rom,n,items,dict(start=f"{here:06X}",end=f"{limit:06X}"))
    old,new = [list(linked_check.records(folder_for(root,key,lang))) for lang in ("jp","en")]
    results = {}
    for line,start,pause,close,origin in PAGES[key]:
        item, = [p for p in items if p["line"]==line and p.get("after_call") and "extra" not in p]
        pc,end = (0xC00000+int(item[k],16) for k in ("offset","stop"))
        check(0xC00000+a<=pc<end<=0xC00000+b,"Wrong source event")
        pop = next(row for row in reversed(old) if row[0]<start and row[1]=="pop" and row[5]==1)
        frame,retained,resume = pop[0],pop[2],pop[6]
        routes.check_return(old,frame,retained,resume,b&65535)
        routes.check_return(new,frame,retained,moved[resume],limit&65535)
        result = dict(start=start,close=close,retained=f"{retained:03X}",returned=frame)
        for lang,source,calls in (("jp",rom,old),("en",image,new)):
            english = lang=="en"
            first,stop = (moved[pc],moved[end]) if english else (pc,end)
            gaps = GAPS.get(line,()) if english else ()
            wait = pause+len(gaps)
            frames = [f for f in range(start,wait) if f not in gaps]
            check(check_steps(calls,source,item,english,first,stop,frames)==retained,"Wrong retained ID")
            tick = check_exit(calls,source,stop,wait,close,key)
            folder = folder_for(root,key,lang)
            paths = [p for p in folder.glob("page*.bin") if int.from_bytes(p.read_bytes()[:2],"little")==tick]
            check(len(paths)==1 and paths[0].with_suffix(".png").exists(),"Missing reply "+str(line))
            path = paths[0]
            result[lang] = wait
            result[lang+"_page"] = path.stem
            if english:
                lines = tuple(row["text"] for row in item["rows"])
                page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
                blocks = tuple((batch.width(text)+15)//16 for text in lines)
                opening_english.verify_tiles(path.read_bytes(),page,blocks,slots=item["width"],
                                             height=item["height"],transparent=key=="6E6")
                if origin:
                    if key=="510":
                        routes.check_page(path,item,tick,*origin)
                    else:
                        longer_check.verify_ink(path.with_suffix(".png"),item,page,*origin,item["width"])
        results[str(line)] = result
    return results


def verify(root,rom,events,images):
    from . import after_call_routes as routes
    results = routes.verify(root,events)
    for key in PAGES:
        results[key] = verify_event(root,rom,key,events[key],images[key])
    check(set(results)==set(LAST) and sum(map(len,results.values()))==16,"Incomplete after-call set")
    for key,lines in results.items():
        for lang in ("jp","en"):
            folder = folder_for(root,key,lang)
            trace = r.read_trace(folder)
            check(trace[-1][1]=="done" and trace[-1][0]>=LAST[key],"Incomplete replay "+folder.name)
            for result in lines.values():
                path = folder/(result[lang+"_page"]+".bin")
                result[lang+"_tiles"] = r.sha(path.read_bytes())
    return dict(images={k:r.sha(v) for k,v in images.items()},scenes=results)


def gallery(root,events,scenes):
    body = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>After a script call · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#edf3ec;font:17px/1.5 system-ui;margin:3em auto;max-width:1040px;padding:0 1em}
h1,h2,summary{color:#ffdc97;line-height:1.3}h1{font-family:Georgia,serif;font-size:clamp(2em,5vw,3em);margin:.3em 0}
p{max-width:72ch}small,figcaption{color:#b9d6ca}
section{display:grid;grid-template-columns:1fr 1fr;gap:1.1em}
figure{margin:1em 0}img,svg{width:100%;display:block;image-rendering:pixelated;margin-top:.4em}
svg{background:#242424}details{padding:.9em 0;border-top:1px solid #40524f}summary{cursor:pointer}
@media(max-width:650px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · MESEN</small>
<h1>Back to the conversation</h1>
<p>After a script calls another event, the game can still remember that other event’s ID.
These 16 comparisons check that the correct English line appears when the conversation resumes.
Both versions closed each window on the same frame with the recorded inputs.</p>
<p>These tests start from a room interaction. Some characters and backgrounds come from the test setup.
Expand individual lines to see the original and the English trial.</p>"""]
    for title,keys in (("Robin",("636","637")),("Other conversations",("057","510","5F4","54E","554","A22")),
                       ("After battle",("6E6","A16"))):
        body.append(f"<h2>{title}</h2>")
        if title=="After battle":
            body.append("<p>The test supplies the flag that lets the scene continue after combat.</p>")
        for key in keys:
            labels = {str(p["line"]):" ".join(row["text"] for row in p["rows"])
                      for p in events[key]["passages"] if "payload" in p}
            for line,info in scenes[key].items():
                state = " open" if line=="79835" else ""
                body.append(f'<details{state}><summary>{key} · {line} · {escape(labels[line])}</summary>')
                if key=="A16":
                    body.append("<p>The text sits above the camera in both versions. The panels below the screenshots "
                                "show the complete text from video memory on a neutral background.</p>")
                elif line in ("66266","66272","66879","64550"):
                    body.append("<p>The empty edge of the window extends beyond the test camera. All letters are visible.</p>")
                body.append("<section>")
                for lang,name in (("jp","Japanese"),("en","English trial")):
                    path = folder_for(root,key,lang)/info[lang+"_page"]
                    tick = int.from_bytes(path.with_suffix(".bin").read_bytes()[:2],"little")
                    png = base64.b64encode(path.with_suffix(".png").read_bytes()).decode()
                    body.append(f'<figure><figcaption>{name} · frame {tick}</figcaption>'
                                f'<img alt="{name}, Steam line {line}" src="data:image/png;base64,{png}">')
                    if key=="A16":
                        body.append(return_check.tile_view(path.with_suffix(".bin")))
                    body.append("</figure>")
                body.append(f'</section><small>Retained event {info["retained"]} · Both close on frame {info["close"]}</small></details>')
    body.append("</body></html>")
    (r.WORK/"after-call-review.html").write_text("\n".join(body),encoding="utf-8")


def finish(root,rom,events,images):
    actual = verify(root,rom,events,images)
    check(actual==json.loads((r.TEST/"after-call.json").read_text()),"Changed after-call replay")
    (root/"results.json").write_text(json.dumps(dict(passed=True,**actual),indent=2)+"\n")
    gallery(root,events,actual["scenes"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=5)
    opts = parser.parse_args()
    check(opts.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(prefix="after-call-",dir=r.WORK))
    print(root,flush=True)
    rom,events,images = build()
    capture(root,rom,images,opts.jobs)
    finish(root,rom,events,images)
    print("PASS 16 passages in 19 replays. Open work/after-call-review.html")


if __name__=="__main__":
    main()
