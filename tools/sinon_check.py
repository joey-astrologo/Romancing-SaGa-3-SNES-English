"""Replay all six Sinon routes on Japanese Rev 1 and the three-event Bold pilot."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from html import escape
import json
from pathlib import Path
import sqlite3
import tempfile

from . import latin, lettering, regression as r, ride_check, sinon, tavern
from .remaster import check


def compare_route(hero, source, pilot):
    """Check both sides of the split, including the window cursor and tile map."""
    delay = 0 if hero in ("khalid","monika") else 120
    # The first pause absorbs a one-frame transition difference on four routes.
    initial = delay + {"julian":1,"sarah":1,"ellen":-1,"thomas":-1}.get(hero,0)
    old,new = [(p/"sinon/steps.tsv").read_text().splitlines() for p in (source,pilot)]
    check(len(old) == len(new) and old, f"{hero} dispatch count changed")
    offset = initial
    visited = set()
    for a,b in zip(old,new):
        t,step = a.split(" ",1)
        if step.startswith("FC1951 "):
            offset = delay
        check(b == f"{int(t)+offset} {step}", f"{hero} dispatch changed at {a}")
        if step.startswith("FC"):
            visited.add(int(step[:6],16)-0xC00000)
    for p,entry,exit_delay in ((source,0,0),(pilot,initial,delay)):
        calls = [(t,v) for t,k,v in r.read_trace(p) if k == "caller"]
        actor = tavern.ROUTES[hero][1]
        via = "847 FC1834" if hero == "khalid" else "849 FA5F90" if p == pilot else "849 FC192A"
        after = {"sarah":"84B 84A FC1A70","thomas":"84B 84A FC1A75"}.get(hero,"84C 84A FC1B61")
        check(calls == [(int(old[0].split()[0])-2+entry, f"84A {via} {actor:02X}"),
                        (int(old[-1].split()[0])+exit_delay, f"{after} {actor:02X}")],
              f"Wrong tavern transfer for {hero}")
    return visited, dict(steps=len(old), screens=sum(" capture " in s for s in old),
                         next_event=after[:3], delay=delay)


def gallery(root,db):
    """Read captions from the private database. Group by speaker when pauses differ."""
    lines = dict(db.execute("SELECT line,en FROM messages WHERE line BETWEEN 59681 AND 59891"))
    lines[59720] = db.execute("SELECT en FROM route_dialogue WHERE hero='julian' AND line=59720").fetchone()[0]
    for kind,token in (("characters","NPCname"),("places","place")):
        for key,name in db.execute("SELECT slot,archive_en FROM slots WHERE category=? AND archive_en IS NOT NULL",(kind,)):
            var = f"[*{token} ${key:02X}]"
            lines = {n:s.replace(var,name) for n,s in lines.items()}
    welcome = lines[59681].rstrip("⏸")
    width = latin.compose(welcome,lettering.EXTENDED)[1]
    check(width <= 144, "Innkeeper greeting overflow")
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sinon · Inside the tavern</title>
<style>
body{background:#111819;color:#f5ecdd;margin:auto;max-width:1060px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.2}h1{font-size:clamp(36px,6vw,68px);margin:.3em 0}
h2{font-size:32px;margin-top:2em}h3,small,a{color:#eec779}p{max-width:75ch}
section{padding:1em 0;border-top:1px solid #445050}h3{margin:0}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px}
img{display:block;image-rendering:pixelated;width:100%;max-width:512px;border-radius:5px}
figure{margin:0}figcaption{font-size:.9rem;color:#b6c9c9;margin:.5em 0}
nav{display:flex;gap:1.2em;flex-wrap:wrap}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; EVENT 84A</small>
<h1>Inside the Sinon tavern</h1>
<p>Original Japanese screens from Mesen. The English captions come from Steam.
Read the pictures in order. A single speech can have different pauses on the two systems.</p>
<nav><a href="#arrival">Arrival</a><a href="#names">Custom names</a>
<a href="#kitchen">Kitchen</a><a href="#ship">Julian and Ellen</a></nav>''']

    def group(title, caption, pictures):
        html.append(f"<section><h3>{escape(title)}</h3><p>{escape(caption)}</p><div>")
        for hero,code,label in pictures:
            folder = root/("mesen-tavern-"+hero)
            path = folder/"follow.png" if code=="84B" else folder/"sinon"/(code+".png")
            data = base64.b64encode(path.read_bytes()).decode()
            html.append(f'<figure><img src="data:image/png;base64,{data}" alt="{escape(label)}">'
                        f'<figcaption>{hero.title()} · {escape(label)}</figcaption></figure>')
        html.append("</div></section>")

    def speech(title, numbers, *screens):
        text = " ".join(" ".join(lines[n].replace("⏸"," ").split()) for n in numbers)
        group(title+" · "+str(numbers[0]),text,[("julian",code,label) for code,label in screens])

    html.append('<h2 id="arrival">All six routes</h2>')
    speech("Innkeeper",[59681],("1950",f"The greeting measures {width} of 144 pixels in Bold."))
    speech("Julian",[59695],("199B","A short timed wait precedes the button pause."))
    speech("Julian",[59720],("19CC","Tom is a nickname here. Ellen comes from the name table."))
    speech("Thomas",[59783],("19E2","Both speech windows stay visible."))
    html.append('<h2 id="names">Eight-character names</h2>')
    group("Julian’s request","The player can rename either Thomas or Ellen on their own route.",
          [("thomas","19CC","The chosen name replaces Tom."),("ellen","19CC","The chosen name replaces Ellen.")])
    html.append('<h2 id="kitchen">The kitchen invitation</h2>')
    speech("Thomas",[59793,59803],("1A1E","Sarah turns before Thomas finishes speaking."),
           ("1A30","The second pause keeps the first sentence."))
    speech("Thomas",[59818],("1A63","The window moves with Thomas without waiting for input."))
    group("Sarah and Thomas enter event 84B","The first kitchen frame shows where these two routes go next.",
          [("sarah","84B","Sarah uses the nickname."),("thomas","84B","Sarah uses the chosen name.")])
    html.append('<h2 id="ship">Julian, Ellen, Khalid and Monika stay</h2>')
    speech("Julian",[59844],("1AA2","The SFC inserts Ellen, Yarmouth and Myules."))
    speech("Ellen",[59864],("1AB4","The upper window opens."),("1ABA","The lower window remains visible."))
    speech("Julian",[59872],("1AD3","The Japanese line mentions Loanne."),("1AED","Steam adds a third pause."))
    speech("Ellen",[59891],("1B03","The upper window grows."),("1B2F","The Japanese line uses Julian’s live name."),
           ("1B5D","Both windows close before event 84C."))
    html.append("</body></html>")
    (r.WORK/"sinon.html").write_text("\n".join(html),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=3)
    opts = parser.parse_args()
    args,old,new,_ = ride_check.cartridges()
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="sinon-"))
    print(root,flush=True)

    def replay(hero,pilot):
        label = "tavern-"+hero
        if pilot:
            tag = label if hero == "monika" else "finale-"+label
            return ride_check.replay(root,args,old,new,"mesen",tag)
        r.run_case(root,args[0],"mesen",label,r.fills()["FF"],tavern.ROUTES[hero][0],args[1],args[3])
        return root/("mesen-"+label)

    visited, report = set(), {}
    with ThreadPoolExecutor(opts.jobs) as pool:
        pairs = {h:[pool.submit(replay,h,p) for p in (False,True)] for h in tavern.ROUTES}
        for hero,pair in pairs.items():
            steps, report[hero] = compare_route(hero,*(t.result() for t in pair))
            visited.update(steps)
            print(hero, report[hero], flush=True)
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        _, layout = sinon.reassemble(db,args[0])
        check(all(pos in visited for pos,_,_ in layout), "Unseen 84A instruction")
        gallery(root,db)
    summary = dict(routes=report, instructions=len(layout), japanese=r.sha(args[0]), pilot=r.sha(new[0]))
    (root/"report.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(f"All {len(layout)} instructions covered. Open work/sinon.html")


if __name__ == "__main__":
    main()
