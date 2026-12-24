"""Replay the two rescue branches and the WRAM glyph reader on Japanese Rev 1."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace

from . import batch, combined, linked_check, opening_english, regression as r
from . import return_check, sfc, window_batch, window_check, windows
from .remaster import check

# Translated script, selector frame, last jump frame, capture numbers.
CASES = {"rescue":(0x4AB,7861,12687,(2,3)), "trio":(0x4AC,9659,13963,(19,22,26))}
SAMPLES = {"memory":b"\x87", "double":b"\x20\xdd", "zero":b"\x00", "blank":b"\x50"}


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = window_batch.scan(db,rom)
    bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(rom)}
    trials = {}
    for case,(n,*_) in CASES.items():
        a,b = bounds[n]
        source = SimpleNamespace(EVENT=n,START=a,END=b,DIGEST=r.sha(rom[a:b]))
        event = report["events"][f"{n:03X}"]
        image,info = return_check.trial(rom,source,event)
        trials[case] = image,info,event
    return rom,trials


def capture(root,rom,trials,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for case,(image,_,_) in trials.items():
            for key,data in (("jp",rom),("en",image)):
                tasks.append(pool.submit(linked_check.replay,root,key+"-"+case,data,
                                         fixture=case,return_event=0x4AB))
        for sample in SAMPLES:
            tasks.append(pool.submit(linked_check.replay,root,sample,rom,fixture=sample,return_event=0x48F))
        for task in tasks:
            task.result()


def check_transition(folder,jump,target):
    rows = list(linked_check.records(folder))
    first,*observed,last = rows[-6:]
    check(first[0:2]==(jump-33,"step") and last[0:2]==(jump,"step")
          and last[3]==first[3]+2,"Wrong transition length or timing")
    check(first[4:]==last[4:] and all(row[1]=="observe" and row[3]==first[3]+1 and
          row[4:]==first[4:] for row in observed),"Changed window during transition")
    trace = r.read_trace(folder)
    handlers = [(t,*v.split()[:3]) for t,k,v in trace if k=="handler" and v.startswith("C024")]
    check(handlers==[(jump-33,"C024D6","00","00"),(jump-33,"C024DC","01","01"),
                     (jump-1,"C024DF","01","00"),(jump-1,"C024E2","00","00")],
          "Changed transition flags or duration")
    check((jump,"event",target) in trace,"Wrong destination")


def check_memory(folder,rom,ops,sample):
    """The indirect reader copies at most one glyph, including its optional second byte."""
    trace = r.read_trace(folder)
    source, = [bytes.fromhex(v[-5:]) for t,k,v in trace if t==7864 and k=="handler"
               and v.startswith("C0327F ")]
    check(source.startswith(sample),"Wrong RAM sample")
    length = 0 if sample[0] in (0,0x50) else len(sample)
    counts = window_check.verify_log(folder/"windows.tsv",rom,{0x48F:ops})
    rows = list(linked_check.records(folder))
    check(rows[2][:4]==(7864,"step",0x48F,0xFB3348) and rows[-2][3]==0xFB334C,
          "Wrong memory command or return")
    check(counts["draws"]==1+bool(length) and rows[-2][12:]==((0x101,14) if length else (0x100,0)),
          "Wrong indirect advance")
    if length:
        check(rows[4][3:8]==(0x7ED56D,0xD56D+length,1,0xFB334C,0x3381) and
              rows[5][1:4]==("pop",0x48F,0x7ED56D+length),"Wrong indirect buffer or return slot")
    return length


# First 16x16 tile allocation for each row, including tiles held by the other speaker.
STARTS = {47547:(7,11),47564:(4,),47883:(43,),47909:(0,7),47961:(0,8)}


def compare(root,case,rom,info,event):
    n,trigger,jump,pages = CASES[case]
    jp,en = (root/(lang+"-"+case) for lang in ("jp","en"))
    items = [p for p in event["passages"] if "payload" in p]
    old,markers,names,stock = return_check.compare_path(jp,en,rom,n,items,info,n,(jump,"step"),trigger)
    target = "4AD FB 3F71 3FDB" if case=="rescue" else "4AE FB 3FDB 4096"
    for folder in (jp,en):
        check_transition(folder,jump,target)
    check(len(pages)==len(items),"Wrong number of English pages")
    frames = {}
    for i,item in zip(pages,items):
        lines = tuple(row["text"] for row in item["rows"])
        blocks = tuple((row["pixels"]+15)//16 for row in item["rows"])
        page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
        name = f"page{i}.bin"
        tick = opening_english.verify_tiles((en/name).read_bytes(),page,blocks,starts=STARTS[item["line"]],
                                           slots=item["width"],height=item["height"],transparent=True)
        check(tick==int.from_bytes((jp/name).read_bytes()[:2],"little"),"Changed capture time")
        frames[item["line"]] = tick
    for path in jp.glob("page*.bin"):
        if int(path.stem[4:]) not in pages:
            check(path.read_bytes()==(en/path.name).read_bytes(),"Changed neighboring Japanese tiles")
            check(r.screenshot(path.with_suffix(".png"))==r.screenshot(en/(path.stem+".png")),
                  "Changed neighboring Japanese screen")
    return dict(records=len(old),blocks=len(markers),stock=stock,ram=len(names),frames=frames,jump=jump)


def fingerprints(root,trials):
    results = {}
    for case,(image,info,_) in trials.items():
        check(r.sha(image)==info["sha256"],"Wrong trial image")
        results[case] = info["sha256"]
        for lang in ("jp","en"):
            folder = root/(lang+"-"+case)
            count = 17 if case=="rescue" else 26
            files = [folder/f"page{i}" for i in range(1,count+1)]
            results[folder.name] = dict(
                screens=r.sha("".join(r.screenshot(p.with_suffix(".png")) for p in files).encode()),
                tiles=r.sha(b"".join(p.with_suffix(".bin").read_bytes() for p in files)),
                calls=r.sha((folder/"calls.tsv").read_bytes()),trace=r.sha((folder/"trace.tsv").read_bytes()))
    for sample in SAMPLES:
        results[sample] = r.sha((root/sample/"calls.tsv").read_bytes())
    return results


def finish(root,rom,trials):
    ops = windows.decode(rom,0x3B3346,0x3B3381)
    lengths = {key:check_memory(root/key,rom,ops,value) for key,value in SAMPLES.items()}
    cases = {key:compare(root,key,rom,info,event) for key,(_,info,event) in trials.items()}
    pins = json.loads((r.TEST/"rescue.json").read_text())
    for key,value in fingerprints(root,trials).items():
        check(value==pins[key],"Changed rescue reference "+key)
    result = dict(passed=True,cases=cases,glyph_bytes=lengths)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root,trials):
    from html import escape
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voices in the dark · Romancing SaGa 3</title>
<style>
body{margin:auto;max-width:1048px;padding:4vw;background:#101819;color:#f5ecdd;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15}h1{font-size:clamp(38px,6vw,62px);margin:.35em 0}
h2{margin-top:1.6em}small,figcaption{color:#efca83}p{max-width:76ch;color:#c9d5d2}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img{display:block;width:100%;max-width:512px;image-rendering:pixelated}
figcaption{margin-bottom:8px}h3{margin:1.5em 0 .5em}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; SCRIPT TESTS</small>
<h1>Voices in the dark</h1>
<p>The game darkens the scene before the speakers call out. Both versions show the dialogue
against black. The Japanese lines next to the English belong to other parts of the conversation.</p>
<p>These are full Mesen captures from two temporary trials. Both start the rescue script from
Katarina’s room. Each trial changes one event and keeps the selected Bold spacing.</p>"""]
    for key,(_,_,event) in trials.items():
        n,_,jump,pages = CASES[key]
        title = "Calling for help" if key=="rescue" else "A third voice"
        parts.append(f"<h2>{title} · {n:03X}</h2>")
        for item,i in zip((p for p in event["passages"] if "payload" in p),pages):
            text = escape(" ".join(row["text"] for row in item["rows"]))
            parts.append(f'<h3>{text}</h3><small>Steam line {item["line"]} · '
                         f'{item["width"]} × {item["height"]} blocks</small><section>')
            for lang,label in (("jp","Japanese original"),("en","English trial")):
                folder = root/(lang+"-"+key)
                tick = int.from_bytes((folder/f"page{i}.bin").read_bytes()[:2],"little")
                png = base64.b64encode((folder/f"page{i}.png").read_bytes()).decode()
                parts.append(f'<figure><figcaption>{label} · frame {tick}</figcaption>'
                             f'<img alt="{label}, line {item["line"]}" src="data:image/png;base64,{png}"></figure>')
            parts.append("</section>")
        parts.append(f"<p>Both versions reach event {n+2:03X} on frame {jump}.</p>")
    parts.append("</body></html>")
    (r.WORK/"rescue-review.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="rescue-"))
    print(root,flush=True)
    rom,trials = build()
    capture(root,rom,trials,args.jobs)
    finish(root,rom,trials)
    gallery(root,trials)
    print("PASS five speeches and four RAM inputs. Open work/rescue-review.html")


if __name__=="__main__":
    main()
