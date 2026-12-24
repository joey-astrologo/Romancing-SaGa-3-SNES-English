"""Compare the three-event cartridge with a passing --bold --saves run."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import combined, core_room, lettering, opening_english, regression as r, relocation
from . import ride, selector_probe, storm
from .remaster import check

ROUTES = ("finale-tavern-julian","finale-tavern-thomas","finale-tavern-sarah",
          "finale-tavern-ellen","finale-mikhail","tavern-monika")
SOURCE = "tavern-julian"


def cartridges():
    rom,layout,room = r.verify_db(r.rom_bytes())
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        args = rom,layout,r.opening_fit.measure(db,rom,layout),room,r.font.english(db)
        lines = ride.english(db)
    old = combined.build(*args, face=lettering.BOLD)
    new = combined.build(*args, storage=True, directory=True, face=lettering.BOLD, ride_lines=lines)
    check(new[1:3] == old[1:3], "Existing English scripts changed")
    glyphs = dict(new[2][0].glyphs)
    glyphs.update(lettering.EXTENDED)
    horse = ride.compile_event(rom,lines,glyphs)
    return args,old,new,horse


def sessions():
    yield from combined.pair_keys(core_room.CORES,r.fills())
    yield "mesen", SOURCE
    yield "mesen", "tavern-monika"
    for core in core_room.CORES:
        yield core, "before"
        yield core, "after"


def replay(root, args, old, new, core, label, arrival_scene=None, keep_name=False, custom_sarah=False, custom_julian=False):
    rom,layout,_,room,lines = args
    image,records,pages,_ = new
    seeds = r.fills()
    if label in ("before","after"):
        folder = root/(core+"-"+label)
        folder.mkdir()
        r.launch_core(folder,old[0] if label=="before" else image,core,seeds["FF"],"ride")
        return folder
    original = label == SOURCE
    tag = label if original else "integrated-"+label
    opening = label.startswith("finale-")
    route = storm.CASES[label[7:]] if opening else 6 if label=="tavern-monika" else 7 if label.startswith("english-") else 0
    r.run_case(root,rom if original else image,core,tag,seeds.get(label.removeprefix("english-"),seeds["FF"]),
               route,layout,room if opening or original else records,
               english_lines=combined.menu_lines(lines,lettering.BOLD),
               page=pages if opening and core=="mesen" else None,
               storage=None if original else "trial",ride=original or label in ROUTES,arrival_scene=arrival_scene,keep_name=keep_name,
               custom_sarah=custom_sarah,custom_julian=custom_julian)
    return root/(core+"-"+tag)


def capture(root, builds, jobs):
    args,old,new,_ = builds
    with ThreadPoolExecutor(jobs) as pool:
        tasks = {key: pool.submit(replay,root,args,old,new,*key) for key in sessions()}
        for key, task in tasks.items():
            print(task.result().name,flush=True)


def window(folder, horse, source, label):
    """Validate every draw, the timed close and both exits independently."""
    log = folder/"ride"
    steps = [(int(t),int(pc,16),int(op,16)) for t,pc,op in
             (row.split() for row in (log/"steps.tsv").read_text().splitlines())]
    start = steps[0][0]
    check(steps[:2] == [(start,0xFA5E80,0x3C),(start+3,0xFA5E84,0x4F)], "Wrong window setup")
    draws = [(start+4+i,relocation.BUS+pos,token[0]) for i,(pos,token) in enumerate(horse.dispatches())]
    check(steps[2:25] == draws and steps[25:27] == [
        (start+27,0xFA5EED,0x2B),(start+156,0xFA5EEF,0x2A)], "Wrong draw or wait timing")
    original = [(int(t),int(pc,16),int(op,16)) for t,pc,op in
                (row.split() for row in (source/"ride/steps.tsv").read_text().splitlines())]
    check(original[24] == (original[0][0]+156,0xFC1889,0x2A), "Unexpected original close")
    delta = 0xFA5EEF - 0xFC1889
    tail = [(pc+delta,op) for _,pc,op in original[24:]]
    mikhail = label == "finale-mikhail"
    check([(pc,op) for _,pc,op in steps[26:]] == (tail[:-2] if mikhail else tail),
          "Changed dismount, rain or exit dispatch")
    events = [(t,v[:3]) for t,k,v in r.read_trace(folder) if k=="event"]
    check((steps[-1][0],"845" if mikhail else "84A") in events, "Wrong horse exit")
    check(opening_english.verify_tiles((log/"window.bin").read_bytes(),horse,ride.BLOCKS) == start+37,
          "Wrong horse capture timing")
    indices = bytes(c-128 for token in horse.tokens for c in token[1:])
    check((log/"widths.bin").read_bytes() == bytes(i+j for i in indices for j in (0,1)),
          "Changed horse font reads")
    return indices


def check_core(root,core,pins):
    shots = {}
    for label in ("before","after"):
        folder = root/(core+"-"+label)
        data = json.loads((folder/"core.json").read_text())
        check(data["frames"] == 5200 and data["route"] == "ride"
              and data["captures"] == {"3352":"window","5200":"tavern"}, "Missing ride frames")
        state = data["state"]
        if core == "bsnes":
            check(not state, "Unexpected bsnes RAM")
        else:
            check(set(state) == {"3312","3313","3352","3470","5191","5192","5200"}
                  and state["3312"]["event"] == "848" and state["5200"]["event"] == "84A",
                  "Wrong ride handoff")
            for tick in ("3352","3470","5191"):
                point = state[tick]
                check(point["event"] == "849" and point["active"] == 1 and point["hero"] == 0,
                      "Wrong active event")
            cursor = "FA5EEF" if label=="after" else "FC1889"
            check(state["3352"]["pc"] == state["3470"]["pc"] == cursor, "Unexpected timed wait")
        shots[label] = core_room.fingerprints(folder,core,("window","tavern"))
        check(shots[label]["window"] == pins[label], f"Wrong window on {core}")
    check(shots["before"]["tavern"] == shots["after"]["tavern"], f"Tavern changed on {core}")
    return shots


def verify(root, reference, builds):
    args,old,new,horse = builds
    prior = json.loads((reference/"results.json").read_text())
    check(prior["passed"] and prior["bold"]["sha256"] == old[-1]["sha256"], "Expected passing Bold reference")
    pins = json.loads((r.TEST/"ride.json").read_text())
    dialogue = json.loads((r.TEST/"dialogue.json").read_text())
    cases = {}
    source = root/("mesen-"+SOURCE)
    check(core_room.fingerprints(source/"ride","mesen",("window",))["window"] == pins["before"],
          "Unexpected Japanese ride")
    for core,label in sessions():
        if label in ("before","after"):
            continue
        jp = label == SOURCE
        monika = label == "tavern-monika"
        key = core+"-"+("" if jp else "integrated-")+label
        folder = root/key
        ref = core+"-"+("" if jp or monika else "bold-")+label
        other = reference/ref
        case = prior["cases"][ref]
        check(case.get("rom",prior["rom"]) == (prior["rom"] if jp or monika else old[-1]["sha256"])
              and case["sram"] == r.sha((folder/"initial.srm").read_bytes()), "Wrong replay pair")
        expected = json.loads((other/"observed.json").read_text())
        if core == "mesen" and label in ("english-door","english-wait"):
            field = "locked" if label=="english-door" else "outcome"
            expected[field] = dialogue[label[8:]][field]
        actual = json.loads((folder/"observed.json").read_text())
        r.compare(actual,expected)
        check(len(actual)==case["comparisons"],"Wrong reference count")
        result = dict(reference=ref,comparisons=len(actual))
        if core=="mesen":
            rows = r.read_trace(folder)
            relocation.compare_rows(r.read_trace(other), rows if jp else ride.original_trace(rows,monika))
            extra = b""
            if label in ROUTES:
                extra = window(folder,horse,source,label)
                check(core_room.fingerprints(folder/"ride","mesen",("window",))["window"] == pins["after"],
                      f"Wrong horse window on {label}")
                result["ride_reads"] = len(extra)
            if monika:
                check((folder/"masks.bin").read_bytes() == extra,"Wrong Monika masks")
            elif not jp:
                combined.verify_masks(folder,label.startswith("finale-"),extra)
        else:
            check((folder/"core.json").read_bytes()==(other/"core.json").read_bytes(), "Core state changed")
        cases[key] = result
    return dict(cases=cases,cores={c:check_core(root,c,pins) for c in core_room.CORES})


def gallery(root):
    import base64
    from PIL import Image
    html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Monika’s ride · Romancing SaGa 3</title>
<style>
body{max-width:1048px;margin:auto;background:#0c131d;color:#fff4dd;padding:36px 18px;font:16px/1.5 system-ui}
b,figcaption{color:#ebc67a}b{font-size:12px;letter-spacing:.15em}
h1{font:40px Georgia;margin:8px 0}p{color:#cad6e5;margin:8px 0 20px}
section{display:grid;grid-template-columns:1fr 1fr;gap:24px}
figure{margin:0}figcaption{padding:8px 0}img{display:block;width:100%;image-rendering:pixelated;border-radius:4px}
@media(max-width:760px){section{grid-template-columns:1fr}body{max-width:512px}}
</style>
<b>ROMANCING SAGA 3 &nbsp; / &nbsp; EVENT 849</b>
<h1>Monika’s ride</h1>
<p>After the clouds roll in, Monika urges her horse onward. The dialogue closes automatically.
Both versions reach the next scene on the same schedule.</p><section>"""
    for name,caption in ((SOURCE,"Japanese Rev 1"),("integrated-finale-tavern-julian","English · Bold")):
        path = root/("mesen-"+name)/"ride/window.png"
        with Image.open(path) as image:
            check(image.size == (256,224) and image.format=="PNG", "Wrong ride capture")
            image.verify()
        png = base64.b64encode(path.read_bytes()).decode("ascii")
        html += f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" src="data:image/png;base64,{png}"></figure>'
    html += """</section><p>Captured in Mesen on Julian’s route. The three English lines use 58, 139 and 114 of 144 pixels, including the outline.</p></html>"""
    target = r.WORK/"monika-ride.html"
    target.write_text(html)
    print(target)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("reference", type=Path, help="passing regression directory with --bold --saves")
    ap.add_argument("--jobs", type=int, default=6)
    options = ap.parse_args()
    prior = json.loads((options.reference/"results.json").read_text())
    check(options.jobs > 0 and prior["passed"] and "bold" in prior.get("saves",{}),
          "Need a passing --bold --saves reference and positive worker count")
    builds = cartridges()
    args,old,new,horse = builds
    root = Path(tempfile.mkdtemp(prefix="ride-",dir=r.WORK))
    print(root,flush=True)
    sweeps = selector_probe.run(root,r.MESEN,args[0],new[0],new[-1]["events"])
    capture(root,builds,options.jobs)
    report = verify(root,options.reference,builds)
    report.update(image=new[-1],sweeps=sweeps,save_cases={})
    images = {"japanese":args[0],"bold":old[0],"ride":new[0]}
    errors = []
    report["saves"] = r.savegame.run(root,images,json.loads((r.TEST/"savegame.json").read_text()),
                                     r.launch_core,options.jobs,report["save_cases"],errors)
    report["passed"] = not errors
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    check(not errors,f"Failed saves {errors}")
    gallery(root)
    print(f"PASS {len(report['cases'])} paired replays, {len(report['cores'])} core pairs, "
          f"{len(report['save_cases'])} save sessions and two CPU sweeps")


if __name__ == "__main__":
    main()
