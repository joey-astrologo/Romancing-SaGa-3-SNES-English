"""Compare the two live name paths and overlapping tavern windows with the arrival pilot."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import arrival, arrival_check, combined, core_room, exchange, lettering, regression as r
from . import relocation, ride, ride_check, selector_probe, tavern
from .remaster import check


def cartridges():
    args,_,old,previous = arrival_check.cartridges()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        lines = exchange.english(db)
        horse = ride.english(db)
    new = combined.build(*args,storage=True,directory=True,face=lettering.BOLD,ride_lines=horse,
                         arrival_lines=previous.lines,exchange_lines=lines)
    glyphs = {**old[2][0].glyphs,**lettering.EXCHANGE}
    scene = exchange.compile_event(args[0],previous,lines,glyphs)
    check(new[1:3]==old[1:3], "Room or opening changed")
    check(new[0][arrival.TARGET:arrival.TARGET+len(scene.data)]==scene.data,
          "Wrong exchange payload")
    return args,old,new,previous,scene


def capture(root,builds,jobs,*,tavern_route="exchange"):
    args,old,new,arrival,scene = builds
    routes = {arrival_check.route(h) for h in tavern.ROUTES}

    def core_run(core,label,image):
        folder = root/(core+"-"+label)
        folder.mkdir()
        r.launch_core(folder,image,core,r.fills()["FF"],tavern_route)
        return folder

    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for label,image,speech in (("before",old,arrival),("after",new,scene)):
            base = root/label
            base.mkdir()
            if tavern_route=="ending":
                tasks.append(pool.submit(ride_check.replay,base,args,old,image,"mesen",
                                         arrival_check.route("julian"),speech,custom_julian=True))
            if tavern_route in ("kitchen","ship","ending"):
                tasks.append(pool.submit(ride_check.replay,base,args,old,image,"mesen",
                                         arrival_check.route("sarah"),speech,False,True))
            for hero in ("thomas","ellen"):
                tasks.append(pool.submit(ride_check.replay,base,args,old,image,"mesen",
                                         arrival_check.route(hero),speech,True))
        for core,label in ride_check.sessions():
            if label in ("before","after"):
                tasks.append(pool.submit(core_run,core,label,old[0] if label=="before" else new[0]))
            else:
                trial = scene if core=="mesen" and label in routes else None
                tasks.append(pool.submit(ride_check.replay,root,args,old,new,core,label,trial))
        for job in tasks:
            print(job.result().relative_to(root),flush=True)


def saves(root,builds,jobs,versions=("arrival","exchange")):
    args,old,new,_,_ = builds
    images = {"japanese":args[0],versions[0]:old[0],versions[1]:new[0]}
    cases,errors = {},[]
    results = r.savegame.run(root,images,json.loads((r.TEST/"savegame.json").read_text()),
                             r.launch_core,jobs,cases,errors)
    (root/"saves.json").write_text(json.dumps(dict(saves=results,cases=cases),indent=2)+"\n")
    check(not errors, f"Failed saves {errors}")
    return results,cases


def compare_steps(before,after,scene):
    """The English request moves Ellen's lookup to row three. Compare both
    complete name sequences independently of the frame at which they start."""
    a,b = [(d/"sinon/steps.tsv").read_text().splitlines() for d in (before,after)]
    check(len(a)==len(b) and a, "Wrong exchange dispatch count")
    def names(stream):
        return [row.split()[1:3] for row in stream if row.split()[1].startswith(("7E","player","table"))]
    check(names(a)==names(b), "Wrong name source or expansion")
    def events(stream,head,pause):
        previous = None
        writing = False
        for row in stream:
            t,addr,*rest = row.split()
            if addr==head:
                writing = True
                yield t,rest
            if writing:
                if addr in ("player","table"):
                    check(int(t)==previous[0],"Late name lookup")
                    continue
                if previous:
                    # The interpreter needs one additional frame to leave RAM.
                    returning = previous[1].startswith("7E") and addr.startswith("FC")
                    check(int(t)==previous[0]+1+returning and rest[1:3]==previous[2],
                          "Wrong request timing or window")
                previous = (int(t),addr,rest[1:3])
                if addr!=pause:
                    continue
                writing = False
            if addr=="capture" or addr.startswith("FC"):
                # The cursor within a window changes with the Latin advances.
                # Both tile maps and the starting slots are verified separately.
                yield t,rest if addr=="capture" else rest[:3]
        check(previous and not writing, "Missing request or pause")
    jp = list(events(a,"FCE51E","FCE53B"))
    en = list(events(b,"FCE51E",f"{scene.request_pause+relocation.BUS:06X}"))
    check(len(jp)==len(en),"Missing exchange handoff")
    replies = reply_frames(a)
    for x,y in zip(jp,en):
        if x[0] in replies:
            check(x[1][1:]==y[1][1:] and x[0]==y[0],"Wrong reply window or frame")
        else:
            check(x==y,f"Changed control, frame or active window at {x}")


def reply_frames(rows):
    return {s.split()[0] for s in rows if "FCE548" <= s.split()[1] < "FCE551"}


def pair(before,after,hero,old,scene,keep=False):
    expected = json.loads((before/"observed.json").read_text())
    pins = json.loads((r.TEST/"exchange.json").read_text())
    variant = hero if hero in ("thomas","ellen") else "common"
    if keep:
        variant = "thomas-default" if hero=="thomas" else "common"
    expected.update(request=pins[variant]["19CC"],answer=pins[variant]["19E2"])
    r.compare(json.loads((after/"observed.json").read_text()),expected)
    controls = [row for row in old.original_trace(r.read_trace(before)) if row[1] not in ("read","source")]
    relocation.compare_rows(controls,scene.original_trace(r.read_trace(after)))
    compare_steps(before,after,scene)
    extra = scene.extra_indices(hero,keep)
    check((before/"masks.bin").read_bytes()+extra==(after/"masks.bin").read_bytes(),"Changed font reads")
    return dict(comparisons=len(expected),exchange_reads=len(extra),
                screens=len(list((after/"sinon").glob("*.png"))))


def check_core(root,core,scene):
    common = json.loads((r.TEST/"sinon.json").read_text())["common"]
    common.update(json.loads((r.TEST/"arrival.json").read_text()))
    shots = {}
    for label in ("before","after"):
        folder = root/(core+"-"+label)
        worker = json.loads((folder/"core.json").read_text())
        check(worker["route"]=="exchange" and worker["frames"]==5610 and
              worker["captures"]=={"5300":"welcome","5442":"weather","5550":"request","5610":"answer"},
              f"Incomplete exchange on {core}")
        trial = label=="after"
        if trial:
            common.update(json.loads((r.TEST/"exchange.json").read_text())["common"])
        for name,key,y in (("welcome","1950",None),("weather","199B",130),
                           ("request","19CC",194),("answer","19E2",None)):
            check(arrival_check.core_mask(folder/(name+".png"),core,y)==common[key],
                  f"Wrong exchange {name} on {core}")
        ram = worker["state"]
        if core=="bsnes":
            check(not ram,"Unexpected bsnes RAM")
        else:
            check(set(ram)==set(worker["captures"]), "Incomplete exchange RAM samples")
            pcs = (scene.pause,scene.wait+2,scene.request_pause,scene.answer_pause) if trial else (
                scene.pause,scene.wait+2,exchange.TAIL+scene.delta,exchange.END+scene.delta)
            for frame,pos in zip(("5300","5442","5550","5610"),pcs):
                check(ram[frame]==dict(event="84A",pc=f"{pos+relocation.BUS:06X}",
                      end="E706" if trial else "E6D2",active=1,hero=0,
                      name="85ABAE0000000000" if int(frame)>=5550 else "8CA8000000000000"),
                      f"Wrong exchange state on {core} at {frame}")
        shots[label] = core_room.fingerprints(folder,core,("welcome","weather","request","answer"))
    return shots


def verify_matrix(root,reference,builds,compare_pair,prior_extras=()):
    _,old,_,arrival,scene = builds
    prior = json.loads((reference/"results.json").read_text())
    check(prior["passed"] and old[3]["sha256"]==prior["image"]["sha256"],"Wrong reference image or failed suite")
    routes = {"mesen-integrated-"+arrival_check.route(h):h for h in tavern.ROUTES}
    cases = {}
    dialogue = json.loads((r.TEST/"dialogue.json").read_text())
    check(set(prior_extras)<=prior["cases"].keys(),"Missing reference name pairs")
    for name,case in prior["cases"].items():
        if name in prior_extras:
            continue
        before,after = reference/name,root/name
        check((before/"initial.srm").read_bytes()==(after/"initial.srm").read_bytes(),"Wrong seed")
        if name in routes:
            item = compare_pair(before,after,routes[name],arrival,scene)
        else:
            expected = json.loads((before/"observed.json").read_text())
            if name in ("mesen-integrated-english-door","mesen-integrated-english-wait"):
                label = name.split("-")[-1]
                field = "locked" if label=="door" else "outcome"
                expected[field] = dialogue[label][field]
            r.compare(json.loads((after/"observed.json").read_text()),expected)
            item = dict(comparisons=len(expected))
            if name.startswith("mesen-"):
                relocation.compare_rows(r.read_trace(before),r.read_trace(after))
            else:
                check((before/"core.json").read_bytes()==(after/"core.json").read_bytes(),"Changed core state")
        check(item["comparisons"]==case["comparisons"],"Missing paired screen")
        for file in ("ride/steps.tsv","ride/widths.bin","ride/window.bin","masks.bin"):
            if file=="masks.bin" and name in routes:
                continue
            if (before/file).exists():
                check((before/file).read_bytes()==(after/file).read_bytes(),f"Changed {name}/{file}")
        cases[name]=item
    check(routes.keys()<=cases.keys() and len(cases)==41,"Incomplete tavern matrix")
    return cases


def verify(root,reference,builds):
    _,_,_,arrival,scene = builds
    cases = verify_matrix(root,reference,builds,pair)
    for hero in ("thomas","ellen"):
        name = "mesen-integrated-"+arrival_check.route(hero)
        cases["default-"+hero] = pair(root/"before"/name,root/"after"/name,hero,arrival,scene,True)
    return dict(cases=cases,cores={core:check_core(root,core,scene) for core in core_room.CORES})


def gallery(root):
    html,show = arrival_check.gallery_page("Julian and Thomas", "By all means.",
        "Julian asks Thomas for a moment with Ellen. These are Mesen screenshots from the "
        "Sinon tavern. The English dialogue uses the original width of D · Bold.")

    def route(hero):
        return "mesen-integrated-"+arrival_check.route(hero)

    julian = root/route("julian")
    html.append("""<h2>Two windows, one conversation</h2>
<p>Thomas answers in the upper window. Julian’s question stays visible below him.</p><section>""")
    show(root/"mesen-tavern-julian","19E2","Japanese · Julian’s route")
    show(julian,"19E2","English · Julian’s route")
    html.append("""</section><h2>Tom or Thomas?</h2><p>Five routes use the nickname.
Choosing Thomas makes Julian use the name you accepted on the naming screen.</p><section>""")
    show(julian,"19CC","Julian’s route · nickname")
    show(root/"after"/route("thomas"),"19CC","Thomas’s route · default name")
    html.append("""</section><h2>Eight characters</h2><p>These names were entered on the Japanese
keyboard. Each takes a full line with its punctuation. Look for the comma on the first line
and the question mark on the last.</p><section>""")
    show(root/route("thomas"),"19E2","Thomas’s route · custom name")
    show(root/route("ellen"),"19E2","Ellen’s route · custom name")
    html.append("""</section><h2>Back to the kitchen</h2><p>On Ellen’s route, keeping her name
gives the same English question as Julian’s route. The next speech switches back to Japanese
when Thomas asks Sarah to help.</p><section>""")
    show(root/"after"/route("ellen"),"19E2","Ellen’s route · default name")
    show(julian,"1A1E","Julian’s route · next speech")
    html.append("</section></body></html>")
    (r.WORK/"exchange.html").write_text("\n".join(html),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference",type=Path,help="passing tools.arrival_check directory")
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    builds = cartridges()
    args,old,new,_,_ = builds
    prior = json.loads((opts.reference/"results.json").read_text())
    check(opts.jobs>0 and prior["passed"] and prior["image"]["sha256"]==old[3]["sha256"],
          "Expected passing arrival reference and positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="exchange-"))
    print(root,flush=True)
    sweeps = selector_probe.run(root,r.MESEN,args[0],new[0],new[3]["events"])
    capture(root,builds,opts.jobs)
    report = verify(root,opts.reference,builds)
    results,cases = saves(root,builds,opts.jobs)
    report.update(sweeps=sweeps,image=new[3],saves=results,save_cases=cases,passed=True)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    gallery(root)
    print(f"PASS {len(report['cases'])} paired checks, three core pairs, "
          f"{len(cases)} save sessions and two CPU sweeps. Open work/exchange.html")


if __name__ == "__main__":
    main()
