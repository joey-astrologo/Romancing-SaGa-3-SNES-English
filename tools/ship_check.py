"""Compare the ship conversation against the kitchen pilot."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import arrival, arrival_check, combined, core_room, exchange_check, kitchen_check, lettering, ship
from . import regression as r, relocation, ride, selector_probe
from .remaster import check


def cartridges():
    args,_,old,_,previous = kitchen_check.cartridges()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        words = ship.english(db)
        horse = ride.english(db)
    new = combined.build(*args,storage=True,directory=True,face=lettering.BOLD,ride_lines=horse,
                         arrival_lines=previous.lines,exchange_lines=previous.text,kitchen_lines=previous.words,
                         ship_lines=words)
    scene = ship.compile_event(args[0],previous,words,{**old[2][0].glyphs,**lettering.SHIP})
    check(new[1:3]==old[1:3] and new[0][arrival.TARGET:arrival.TARGET+len(scene.data)]==scene.data,
          "Wrong ship payload")
    return args,old,new,previous,scene


def run(root,builds,jobs):
    args,_,new,_,_ = builds
    sweeps = selector_probe.run(root,r.MESEN,args[0],new[0],new[3]["events"])
    (root/"sweeps.json").write_text(json.dumps(sweeps,indent=2)+"\n")
    exchange_check.capture(root,builds,jobs,tavern_route="ship")
    exchange_check.saves(root,builds,jobs,("kitchen","ship"))


# Myules is the last lookup across both replies. The following Japanese
# speech overwrites the same buffer with a third, untranslated place.
CONTINUATION = {
    "5980":("ship",ship.NEWS,"A1B5AA8E00000000"),
    "6018":("okay",ship.OKAY,"A1B5AA8E00000000"),
    "6072":("what",ship.END,"A1B5AA8E00000000"),
    "6155":("follow",0x3C1AD3,"AC82E59800000000"),
}


def compare_steps(before,after,previous,scene):
    """The names remain live. English word order moves the two place calls."""
    old,new = [(d/"sinon/steps.tsv").read_text().splitlines() for d in (before,after)]
    check(old and len(old)==len(new),"Wrong ship dispatch count")
    def names(rows):
        return [(int(t),addr,fields[0]) for t,addr,*fields in map(str.split,rows)
                if addr.startswith("7E") or (fields and fields[0]=="3B")]
    calls = []
    shift = 0
    for tick,addr,code in names(old):
        if addr.startswith("FC"):
            pos = int(addr,16)-relocation.BUS-previous.tail_delta
            shift = {ship.FROM:6,ship.TO:4}.get(pos,0)
            addr = f"{scene.at(pos)+relocation.BUS:06X}"
        calls.append((tick+shift,addr,code))
    check(calls==names(new),"Changed name bytes or place timing")
    # Native RAM expansions take one extra frame on return to bank FC.
    # Account for the moved gaps, then compare every draw and its window.
    def schedule(rows):
        gaps = 0
        prior = ""
        for row in rows:
            t,addr,*fields = row.split()
            if addr.startswith("FC") and prior.startswith("7E"):
                gaps += 1
            yield int(t)-gaps,fields[1:3]
            prior = addr
    check(list(schedule(old))==list(schedule(new)),"Changed ship timing or window")
    for x,y in zip(old,new):
        tick,addr,*fields = x.split()
        now,actual,*values = y.split()
        if addr=="capture" or addr in ("player","table"):
            check(x==y,"Changed pause or name source")
            continue
        if not addr.startswith("FC"):
            continue
        pc = int(addr,16)-relocation.BUS-previous.tail_delta
        if pc<ship.START:
            check(x==y,"Changed text before ship")
            continue
        if ship.START<=pc<ship.NEWS:
            continue
        check(tick==now and fields[1:3]==values[1:3],"Changed reply frame or active window")
        if not (ship.REPLY<=pc<ship.OKAY or ship.OKAY<pc<ship.END):
            check(actual==f"{scene.at(pc)+relocation.BUS:06X}" and fields[0]==values[0],
                  "Changed ship control or destination")


def pair(before,after,hero,previous,scene,keep=False):
    expected = json.loads((before/"observed.json").read_text())
    if hero not in ("thomas","sarah"):
        variant = "custom" if hero=="ellen" and not keep else "common"
        expected["follow"] = json.loads((r.TEST/"ship.json").read_text())[variant]["1AA2"]
    r.compare(json.loads((after/"observed.json").read_text()),expected)
    relocation.compare_rows(previous.original_trace(r.read_trace(before)),scene.original_trace(r.read_trace(after)))
    compare_steps(before,after,previous,scene)
    check((before/"masks.bin").read_bytes()+scene.ship_indices(hero,keep)==(after/"masks.bin").read_bytes(),
          "Changed ship font reads")
    return kitchen_check.motion_case(after,len(expected))


def verify(root,reference,builds):
    _,_,new,previous,scene = builds
    extras = {"default-thomas":"thomas","default-ellen":"ellen","custom-sarah":"sarah"}
    cases = exchange_check.verify_matrix(root,reference,builds,pair,extras)
    for key,hero in extras.items():
        name = "mesen-integrated-"+arrival_check.route(hero)
        cases[key] = pair(root/"before"/name,root/"after"/name,hero,previous,scene,hero!="sarah")
    cores = {core:kitchen_check.check_core(root,core,previous,scene,continuation=CONTINUATION)
             for core in core_room.CORES}
    return kitchen_check.report_for(root,new,cases,cores)


def gallery(root):
    html,show = arrival_check.gallery_page("Julian and Ellen", "A ship from Yarmouth",
        "After Thomas and Sarah leave, Julian has news for Ellen. These Mesen captures use the "
        "Steam wording and the same Bold font as the opening.")
    julian = root/("mesen-integrated-"+arrival_check.route("julian"))
    ellen = root/("mesen-integrated-"+arrival_check.route("ellen"))
    original = root/"mesen-tavern-julian"
    html.append("""<h2>From Yarmouth to Myules</h2><p>The game looks up Ellen’s name and
both ports as Julian speaks. The two ports now come at the ends of the English lines.</p><section>""")
    show(original,"1AA2","Japanese · Julian’s route")
    show(julian,"1AA2","English · Julian’s route")
    html.append("""</section><h2>Ellen’s reply</h2><p>Press A once for “Okay...” and again
for “So what?” Julian’s window stays open below her.</p><section>""")
    show(julian,"1AB4","First pause · Okay...")
    show(julian,"1ABA","Second pause · So what?")
    html.append("""</section><h2>Playing as Ellen</h2><p>Keeping the original name displays
Ellen in Bold. Editing it on the Japanese keyboard preserves the full eight-character name.
The comma still fits, and both place names stay in English.</p><section>""")
    show(root/"after"/ellen.name,"1ABA","Ellen’s route · default name")
    show(ellen,"1ABA","Ellen’s route · eight characters")
    html.append("""</section><h2>The next two pages</h2><p>Julian continues in Japanese.
His earlier lines scroll up, and Ellen’s reply stays visible until the upper window closes.</p><section>""")
    show(julian,"1AD3","Julian continues · first scroll")
    show(julian,"1AED","Julian continues · second page")
    html.append("</section></body></html>")
    (r.WORK/"ship.html").write_text("\n".join(html),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference",type=Path,help="passing tools.kitchen_check directory")
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    builds = cartridges()
    prior = json.loads((opts.reference/"results.json").read_text())
    check(opts.jobs>0 and prior["passed"] and prior["image"]["sha256"]==builds[1][3]["sha256"],
          "Expected passing kitchen reference and positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="ship-"))
    print(root,flush=True)
    run(root,builds,opts.jobs)
    report = verify(root,opts.reference,builds)
    gallery(root)
    print(f"PASS {len(report['cases'])} paired cases, three core pairs, "
          f"{len(report['save_cases'])} save sessions and two CPU sweeps. Open work/ship.html")


if __name__ == "__main__":
    main()
