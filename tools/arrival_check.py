"""Compare the four-event Bold pilot with the tested three-event ride build."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import arrival, combined, core_room, lettering, regression as r, relocation
from . import ride_check, selector_probe, tavern
from .remaster import check


def cartridges():
    args,_,old,horse = ride_check.cartridges()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        lines = arrival.english(db)
    new = combined.build(*args,face=lettering.BOLD,storage=True,directory=True,
                         ride_lines=horse.lines,arrival_lines=lines)
    check(new[1:3] == old[1:3], "Room or opening changed")
    glyphs = {**old[2][0].glyphs, **lettering.TAVERN}
    scene = arrival.compile_event(args[0],lines,glyphs)
    check(new[0][arrival.TARGET:arrival.TARGET+len(scene.data)] == scene.data, "Wrong arrival payload")
    return args,old,new,scene


def route(hero):
    return ("tavern-" if hero=="monika" else "finale-tavern-")+hero


def capture(root,builds,jobs):
    args,old,new,scene = builds
    base = root/"baseline"
    base.mkdir()
    routes = {route(hero) for hero in tavern.ROUTES}

    def core_run(core,label,image):
        folder = root/(core+"-"+label)
        folder.mkdir()
        r.launch_core(folder,image,core,r.fills()["FF"],"arrival")
        return folder

    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(ride_check.replay,base,args,old,old,"mesen",route(h)) for h in tavern.ROUTES]
        for core,label in ride_check.sessions():
            if label in ("before","after"):
                tasks.append(pool.submit(core_run,core,label,old[0] if label=="before" else new[0]))
            else:
                trial = scene if core=="mesen" and label in routes else None
                tasks.append(pool.submit(ride_check.replay,root,args,old,new,core,label,trial))
        for job in tasks:
            print(job.result().relative_to(root),flush=True)


def run_saves(root,builds,jobs):
    args,old,new,_ = builds
    images = {"japanese":args[0],"ride":old[0],"arrival":new[0]}
    cases, errors = {}, []
    saves = r.savegame.run(root,images,json.loads((r.TEST/"savegame.json").read_text()),
                           r.launch_core,jobs,cases,errors)
    (root/"saves.json").write_text(json.dumps(dict(saves=saves,cases=cases),indent=2)+"\n")
    check(not errors,f"Failed save cases {errors}")
    return saves,cases


def compare_steps(before,after):
    """Both streams were checked against the decoded event. Now require timing parity."""
    check(len(before)==len(after) and before, "Arrival changed dispatch count")
    for left,right in zip(before,after):
        a,b = left.split(),right.split()
        check(a[0]==b[0] and len(a)==len(b), f"Arrival timing changed at {left}")
        if len(a)==7:
            # Text uses a different number of tiles. The active window, dimensions
            # and all cursor positions outside the two speeches must still agree.
            drawing = "FC1944" <= a[1] <= "FC1951" or "FC196F" <= a[1] <= "FC199C"
            check(a[3:5] == b[3:5] and (drawing or a[5:] == b[5:]), f"Changed window at {left}")
            if a[1] in ("FC1944","FC196F"):
                check(a[5:] == b[5:], "Moved arrival text origin")
        else:
            check(a==b,f"Changed capture or name source at {left}")


def core_mask(path,core,arrow_y):
    """Convert to SNES colors and account for the later blinking input arrow."""
    from PIL import Image
    with Image.open(path) as image:
        pixels = core_room.pixels(image,core)
    palette = {bytes((31,31,31)):1,bytes((31,31,22)):2}
    mask = bytearray(palette.get(pixels[i:i+3],0) for i in range(0,len(pixels),3))
    if arrow_y:
        for y in range(4):
            start = 256*(arrow_y+y)+232+y
            size = 7-2*y
            check(mask[start:start+size]==b"\x02"*size, "Missing input arrow")
            mask[start:start+size] = bytes(size)
    return "256x224 "+r.sha(mask)


def check_core(root,core,scene):
    expected = json.loads((r.TEST/"sinon.json").read_text())["common"]
    shots = {}
    for label in ("before","after"):
        folder = root/(core+"-"+label)
        report = json.loads((folder/"core.json").read_text())
        check(report["frames"]==5550 and report["route"]=="arrival" and
              report["captures"]=={"5300":"welcome","5442":"weather","5550":"request"},
              "Missing arrival checkpoint")
        trial = label=="after"
        if trial:
            expected.update(json.loads((r.TEST/"arrival.json").read_text()))
        state = report["state"]
        if core=="bsnes":
            check(not state,"Unexpected bsnes state")
        else:
            pcs = (scene.pause,scene.wait+2,0x3C19CC+scene.delta) if trial else (0x3C1950,0x3C199B,0x3C19CC)
            check(set(state)==set(report["captures"]), "Wrong arrival RAM samples")
            for frame,pos in zip(("5300","5442","5550"),pcs):
                check(state[frame] == dict(event="84A",pc=f"{pos+relocation.BUS:06X}",
                      end="E6D2" if trial else "1B63",active=1,hero=0,
                      name="85ABAE0000000000" if frame=="5550" else "8CA8000000000000"),
                      f"{core} changed tavern state at {frame}")
        for name,key,y in (("welcome","1950",None),("weather","199B",130),("request","19CC",194)):
            check(core_mask(folder/(name+".png"),core,y)==expected[key],f"Wrong {name} on {core}")
        shots[label] = core_room.fingerprints(folder,core,("welcome","weather","request"))
    check(shots["before"]["request"]==shots["after"]["request"],"Changed handoff frame")
    return shots


def verify(root,reference,builds):
    args,old,new,scene = builds
    prior = json.loads((reference/"results.json").read_text())
    check(prior["passed"] and old[3]["sha256"]==prior["image"]["sha256"], "Expected passing ride build")
    routes = {"mesen-integrated-"+route(hero) for hero in tavern.ROUTES}
    cases = {}
    dialogue = json.loads((r.TEST/"dialogue.json").read_text())
    for name,case in prior["cases"].items():
        before,after = reference/name, root/name
        expected = json.loads((before/"observed.json").read_text())
        # The existing Japanese references cover two animation phases.
        if name in ("mesen-integrated-english-door","mesen-integrated-english-wait"):
            label = name.split("-")[-1]
            field = "locked" if label=="door" else "outcome"
            expected[field] = dialogue[label][field]
        r.compare(json.loads((after/"observed.json").read_text()),expected)
        check(len(expected)==case["comparisons"] and
              (before/"initial.srm").read_bytes()==(after/"initial.srm").read_bytes(), "Wrong paired case")
        item = dict(comparisons=len(expected))
        if name.startswith("mesen-"):
            rows = r.read_trace(after)
            if name in routes:
                rows = scene.original_trace(rows)
                baseline = root/"baseline"/name
                relocation.compare_rows(r.read_trace(before),r.read_trace(baseline))
                compare_steps(*[(p/"sinon/steps.tsv").read_text().splitlines() for p in (baseline,after)])
                item["arrival_screens"] = len(list((after/"sinon").glob("*.png")))
                item["arrival_reads"] = len(scene.indices)
            relocation.compare_rows(r.read_trace(before),rows)
            if (before/"masks.bin").exists():
                indices = (before/"masks.bin").read_bytes() + (scene.indices if name in routes else b"")
                check((after/"masks.bin").read_bytes()==indices, f"Wrong mask reads on {name}")
            if "ride_reads" in case:
                for file in ("steps.tsv","widths.bin","window.bin"):
                    check((before/"ride"/file).read_bytes()==(after/"ride"/file).read_bytes(),"Changed ride")
        else:
            check((before/"core.json").read_bytes()==(after/"core.json").read_bytes(), "Changed core state")
        cases[name]=item
    check(routes <= cases.keys() and len(cases)==41,"Incomplete arrival matrix")
    return dict(cases=cases,cores={c:check_core(root,c,scene) for c in core_room.CORES})


def gallery_page(title, heading, intro):
    import base64
    from PIL import Image
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#f5ecdd;margin:auto;max-width:1048px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.2}h1{font-size:clamp(36px,6vw,64px);margin:.25em 0}
h2{font-size:30px;margin:1.4em 0 .25em}p{max-width:72ch;color:#c9d5d2;margin:.5em 0 1em}
small,figcaption{color:#efca83}small{letter-spacing:.14em}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,420px),1fr));gap:24px}
img{display:block;image-rendering:pixelated;width:100%%;max-width:512px;border-radius:4px}
figure{margin:0}figcaption{font-size:.9rem;margin:.25em 0}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; 84A</small>
<h1>%s</h1><p>%s</p>''' % (title, heading, intro)]
    def show(folder,key,caption):
        path = folder/"sinon"/(key+".png")
        with Image.open(path) as image:
            check(image.size==(256,224) and image.format=="PNG", "Wrong arrival screenshot")
            image.verify()
        uri = base64.b64encode(path.read_bytes()).decode("ascii")
        html.append(f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" src="data:image/png;base64,{uri}"></figure>')

    return html, show


def gallery(root):
    html, show = gallery_page("Arrival in Sinon", "Out of the rain",
        "Julian arrives at the Sinon tavern after Monika’s ride. These Mesen captures compare "
        "the ride and arrival builds using the same controller inputs.")
    pair = "mesen-integrated-finale-tavern-julian"
    for key,title,note in (("1950","The innkeeper","The 124-pixel greeting fits on one line."),
                           ("199B","Julian","Three lines fit in the original large window. The brief wait before the button prompt is unchanged.")):
        html.append(f"<h2>{title}</h2><p>{note}</p><section>")
        show(root/"baseline"/pair,key,"Previous build · Japanese")
        show(root/pair,key,"Arrival build · English Bold")
        html.append("</section>")
    html.append("""<h2>Next in the arrival build</h2><p>Julian’s next request uses Japanese in this earlier build.
On Thomas’s route the game inserts the chosen name in place of Tom.</p><section>""")
    show(root/pair,"19CC","Julian’s route · nickname")
    show(root/("mesen-integrated-"+route("thomas")),"19CC","Thomas’s route · eight-character name")
    html.append("</section></body></html>")
    (r.WORK/"arrival.html").write_text("\n".join(html),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference",type=Path,help="passing tools.ride_check run")
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    builds = cartridges()
    args,old,new,_ = builds
    prior = json.loads((opts.reference/"results.json").read_text())
    check(opts.jobs>0 and prior["passed"] and prior["image"]["sha256"]==old[3]["sha256"],
          "Expected passing ride reference and positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="arrival-"))
    print(root,flush=True)
    sweeps = selector_probe.run(root,r.MESEN,args[0],new[0],new[3]["events"])
    capture(root,builds,opts.jobs)
    report = verify(root,opts.reference,builds)
    saves,cases = run_saves(root,builds,opts.jobs)
    report.update(sweeps=sweeps,image=new[3],saves=saves,save_cases=cases,passed=True)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    gallery(root)
    print(f"PASS {len(report['cases'])} paired replays, six tavern references, three core pairs, "
          f"{len(cases)} save sessions and two CPU sweeps. Open work/arrival.html")


if __name__ == "__main__":
    main()
