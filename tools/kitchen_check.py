"""Compare the invitation, scroll and moving kitchen window against the exchange pilot."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import arrival, arrival_check, combined, core_room, exchange_check, kitchen, lettering
from . import regression as r, relocation, ride, selector_probe
from .remaster import check


def cartridges():
    args,_,old,_,previous = exchange_check.cartridges()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        words = kitchen.english(db)
        horse = ride.english(db)
    new = combined.build(*args,storage=True,directory=True,face=lettering.BOLD,ride_lines=horse,
                         arrival_lines=previous.lines,exchange_lines=previous.text,kitchen_lines=words)
    scene = kitchen.compile_event(args[0],previous,words,{**old[2][0].glyphs,**lettering.EXCHANGE})
    check(new[1:3]==old[1:3] and new[0][arrival.TARGET:arrival.TARGET+len(scene.data)]==scene.data,
          "Wrong kitchen payload")
    return args,old,new,previous,scene


def run(root,builds,jobs):
    args,_,new,_,_ = builds
    sweeps = selector_probe.run(root,r.MESEN,args[0],new[0],new[3]["events"])
    (root/"sweeps.json").write_text(json.dumps(sweeps,indent=2)+"\n")
    exchange_check.capture(root,builds,jobs,tavern_route="kitchen")
    exchange_check.saves(root,builds,jobs,("exchange","kitchen"))


def compare_steps(before,after,previous,scene):
    """Match every stock command, name expansion, pause and actor turn."""
    old,new = [(base/"sinon/steps.tsv").read_text().splitlines() for base in (before,after)]
    check(len(old)==len(new) and old,"Wrong kitchen dispatch count")
    shifted = 0
    for a,b in zip(old,new):
        tick,addr,*fields = a.split()
        now,actual,*values = b.split()
        if not addr.startswith("FC"):
            check(a==b,"Changed name expansion or capture time")
            continue
        pc = int(addr,16)-relocation.BUS-previous.end_delta
        if pc<kitchen.COMMA:
            check(a==b,"Changed speech before kitchen")
            continue
        # Seven English blocks precede the scroll instead of eight Japanese
        # glyphs. Only the first block after that scroll moves two frames.
        delay = 2 if pc==0x3C1A29 else 0
        shifted += int(bool(delay))
        check(int(now)==int(tick)+delay and fields[1:3]==values[1:3],"Wrong kitchen timing or window")
        if not any(start<=pc<end for start,end,_ in scene.runs):
            check(actual==f"{scene.at(pc)+relocation.BUS:06X}" and values[0]==fields[0],
                  "Changed kitchen control or destination")
    check(shifted==1,"Missing scroll")


def moving(path,core,pin):
    """Track the opaque window and text as a single shape through the walk."""
    from PIL import Image
    with Image.open(path) as image:
        raw = core_room.pixels(image,core)
    palette = {bytes((31,31,31)):1,bytes((31,31,22)):2}
    mask = bytes(palette.get(raw[i:i+3],0) for i in range(0,len(raw),3))
    check(1 in mask and 2 in mask,"Missing moving text or border")
    x = min(i%256 for i,v in enumerate(mask) if v)
    y = min(i//256 for i,v in enumerate(mask) if v)
    offset = x+256*(y-137)
    check(offset>=0 and "256x224 "+r.sha(mask[offset:]+bytes(offset))==pin,"Moving kitchen text or tail changed")
    return x,y


def pair(before,after,hero,previous,scene):
    expected = json.loads((before/"observed.json").read_text())
    r.compare(json.loads((after/"observed.json").read_text()),expected)
    relocation.compare_rows(previous.original_trace(r.read_trace(before)),scene.original_trace(r.read_trace(after)))
    compare_steps(before,after,previous,scene)
    check((before/"masks.bin").read_bytes()+scene.kitchen_indices==(after/"masks.bin").read_bytes(),
          "Changed kitchen font reads")
    return motion_case(after,len(expected))


def motion_case(after,comparisons):
    pin = json.loads((r.TEST/"kitchen.json").read_text())["common"]["1A63"]
    start = moving(after/"sinon/1A63.png","mesen",pin)
    end = moving(after/"sinon/motion/walk.png","mesen",pin)
    check(81<=start[0]<=85 and start[1]==137 and 56<=end[0]<=64 and 137<=end[1]<=143,
          "Unexpected kitchen movement")
    return dict(comparisons=comparisons,motion=[start,end],screens=len(list((after/"sinon").glob("*.png"))))


def check_core(root,core,previous,scene,*,continuation=None,ending=False):
    common = json.loads((r.TEST/"sinon.json").read_text())["common"]
    common.update(json.loads((r.TEST/"arrival.json").read_text()))
    common.update(json.loads((r.TEST/"exchange.json").read_text())["common"])
    captures = {"5300":"welcome","5442":"weather","5550":"request","5610":"answer",
                "5699":"invite","5724":"meal","5797":"kitchen","5820":"walk"}
    route = "ending" if ending else "ship" if continuation else "kitchen"
    if continuation:
        captures.update({tick:entry[0] for tick,entry in continuation.items()})
    if ending:
        captures["6500"]="exit"
    shots = {}
    for label,script in (("before",previous),("after",scene)):
        folder = root/(core+"-"+label)
        worker = json.loads((folder/"core.json").read_text())
        check(worker["route"]==route and worker["frames"]==max(map(int,captures)) and worker["captures"]==captures,
              f"Incomplete kitchen run on {core}")
        if label=="after" or continuation:
            common.update(json.loads((r.TEST/"kitchen.json").read_text())["common"])
        if continuation:
            if label=="after" or ending:
                common.update(json.loads((r.TEST/"ship.json").read_text())["common"])
            if label=="after" and ending:
                common.update(json.loads((r.TEST/"ending.json").read_text())["common"])
            for name,pos,_ in continuation.values():
                check(arrival_check.core_mask(folder/(name+".png"),core,None)==common[f"{pos&65535:04X}"],
                      f"Wrong ship {name} on {core}")
        for name,key,y in (("welcome","1950",None),("weather","199B",130),("request","19CC",194),
                           ("answer","19E2",None),("invite","1A1E",None),("meal","1A30",None)):
            check(arrival_check.core_mask(folder/(name+".png"),core,y)==common[key],
                  f"Wrong kitchen {name} on {core}")
        xy = [moving(folder/(name+".png"),core,common["1A63"]) for name in ("kitchen","walk")]
        check(xy==[(78,137),(56,143)],f"Wrong kitchen position on {core} {xy}")
        ram = worker["state"]
        if core=="bsnes":
            check(not ram,"Unexpected bsnes RAM")
        else:
            check(ram.keys()==captures.keys(),"Wrong kitchen RAM inventory")
            at = script.at if hasattr(script,"at") else lambda pc:pc+script.end_delta
            pcs = (script.pause,script.wait+2,script.request_pause,script.answer_pause,
                   at(kitchen.FIRST),at(kitchen.SECOND),at(kitchen.WAIT+2),at(kitchen.WAIT+2))
            if continuation:
                pcs += tuple(at(pos) for _,pos,_ in continuation.values())
            for frame,pos in zip(captures,pcs):
                name = "8CA8000000000000" if int(frame)<5550 else "85ABAE0000000000" if int(frame)<5699 else "8CA8AE0000000000"
                if continuation and frame in continuation:
                    name = continuation[frame][2]
                check(ram[frame]==dict(event="84A",pc=f"{pos+relocation.BUS:06X}",
                      end=f"{arrival.TARGET+len(script.data) & 65535:04X}",active=1,hero=0,name=name),
                      f"Wrong kitchen state on {core} at {frame}")
            if ending:
                check(ram["6500"]==dict(event="84C",pc="FC1C8F",end="23E7",active=1,hero=0,
                       name="A6A982AE00000000"),f"Wrong Sinon exit on {core}")
        shots[label] = core_room.fingerprints(folder,core,captures.values())
    if ending:
        check(shots["before"]["exit"]==shots["after"]["exit"],f"Changed exit on {core}")
    return shots


def verify(root,reference,builds):
    _,_,new,previous,scene = builds
    cases = exchange_check.verify_matrix(root,reference,builds,pair,("default-thomas","default-ellen"))
    for hero in ("thomas","ellen","sarah"):
        name = "mesen-integrated-"+arrival_check.route(hero)
        key = ("custom-" if hero=="sarah" else "default-")+hero
        cases[key] = pair(root/"before"/name,root/"after"/name,hero,previous,scene)
    cores = {c:check_core(root,c,previous,scene) for c in core_room.CORES}
    return report_for(root,new,cases,cores)


def report_for(root,new,cases,cores):
    saves = json.loads((root/"saves.json").read_text())
    sweeps = json.loads((root/"sweeps.json").read_text())
    check(len(saves["cases"])==36 and all("error" not in item for item in saves["cases"].values()),
          "Incomplete kitchen save suite")
    check(sweeps["pilot"]["lookups"]==sweeps["stress"]["lookups"]==3072,"Incomplete CPU sweeps")
    report = dict(cases=cases,cores=cores,image=new[3],saves=saves["saves"],save_cases=saves["cases"],
                  sweeps=sweeps,passed=True)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


def gallery(root):
    html,show = arrival_check.gallery_page("The kitchen invitation", "Dinner in Sinon",
        "After agreeing to give Julian and Ellen a moment alone, Thomas asks Sarah for help. "
        "These captures come from the game running in Mesen with the original-width Bold font.")
    julian = root/("mesen-integrated-"+arrival_check.route("julian"))
    sarah = root/"after"/("mesen-integrated-"+arrival_check.route("sarah"))
    original = root/"mesen-tavern-julian"
    html.append("""<h2>Sarah’s invitation</h2><p>Thomas turns to Sarah. The second line fills
the row, leaving the first row free for a name of up to eight characters.</p><section>""")
    show(original,"1A1E","Japanese · first pause")
    show(julian,"1A1E","English · default name")
    html.append("""</section><h2>One line scrolls away</h2><p>On Sarah’s route we entered an
eight-character name on the Japanese keyboard. After the button press, her name scrolls
out of view and Thomas’s question stays above the next two lines.</p><section>""")
    show(sarah,"1A1E","Sarah’s route · custom name")
    show(sarah,"1A30","Sarah’s route · second pause")
    html.append("""</section><h2>Asking the innkeeper</h2><p>This window closes automatically.
Its text stays fixed inside the border while the entire window moves with Thomas.</p><section>""")
    show(original,"1A63","Japanese · start of the walk")
    show(julian,"1A63","English · start of the walk")
    show(julian,"motion/walk","English · 23 frames later")
    show(sarah,"motion/walk","Sarah’s route · 23 frames later")
    html.append("""</section><h2>Where the paths split</h2><p>Thomas and Sarah go to the
kitchen. The other four routes stay with Julian and Ellen. Both conversations continue
in Japanese.</p><section>""")
    show(sarah,"../follow","Sarah’s route · kitchen")
    show(julian,"1AA2","Julian’s route · tavern")
    html.append("</section></body></html>")
    (r.WORK/"kitchen.html").write_text("\n".join(html),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference",type=Path,help="passing tools.exchange_check directory")
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    builds = cartridges()
    prior = json.loads((opts.reference/"results.json").read_text())
    check(opts.jobs>0 and prior["passed"] and prior["image"]["sha256"]==builds[1][3]["sha256"],
          "Expected passing exchange reference and positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="kitchen-"))
    print(root,flush=True)
    run(root,builds,opts.jobs)
    report = verify(root,opts.reference,builds)
    gallery(root)
    print(f"PASS {len(report['cases'])} paired cases, three core pairs, "
          f"{len(report['save_cases'])} save sessions and two CPU sweeps. Open work/kitchen.html")


if __name__ == "__main__":
    main()
