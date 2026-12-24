"""Cold-boot Snes9x replays through the forest, Garuda and the war camp."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
from html import escape
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import compatibility, core_boot as core, regression as r
from .remaster import check

# Roster index and internal actor ID differ. Mikhail starts in camp.
HEROES = {"mikhail": (2,5), "julian": (0,0), "khalid": (3,4)}
WALK = {"julian":9336, "khalid":7942}
# Consecutive D-pad holds. Let A pulses resume after the exit trigger.
PATH = ((128,core.RIGHT),(200,core.UP),(56,core.LEFT),(50,core.UP),
        (24,core.RIGHT),(96,core.UP),(48,core.RIGHT),(32,core.UP),
        (40,core.RIGHT),(8,core.UP),(232,core.RIGHT),(132,core.DOWN),
        (40,core.RIGHT),(56,core.DOWN),(40,core.RIGHT),(48,core.DOWN),
        (56,core.RIGHT),(24,core.UP),(72,core.RIGHT),(280,core.UP))
# Absolute video frames. No searching the images for a suitable animation phase.
SHOTS = {
    "mikhail": {7108:"61063",7250:"61089",9300:"61876",9820:"after"},
    "julian": {10100:"woods",10970:"exit",12480:"garuda",26428:"61063",
               26570:"61089",26965:"61192",27800:"after"},
    "khalid": {8706:"woods",9590:"exit",10600:"garuda",24178:"61063",
               24320:"61089",26400:"61876",26640:"61709",26909:"61751",27600:"after"},
}
VERSIONS = ("pilot","expanded","menus")


def press(frame, hero, standard=core.button):
    roster,_ = HEROES[hero]
    if 375 <= frame < 375+30*roster and (frame-375)%30<4:
        return core.DOWN
    if hero in WALK and frame>=WALK[hero]:
        delta = frame-WALK[hero]
        for count,key in PATH:
            if delta<count:
                return key
            delta -= count
    return standard(frame,"field-julian")


def worker(hero, library, extra=None, defer=False):
    """Private process. Register the schedule and sample RAM between frames."""
    ram = None
    sample = core.opening_state
    def observe(ptr):
        nonlocal ram
        ram = ptr
        return sample(ptr)

    def read(addr, size=2):
        return int.from_bytes(ctypes.string_at(ram+addr,size),"little")

    def driver(frame, route):
        # core.run requests a key before emulating each frame. Record the
        # previous frame starting at the first standard work RAM sample.
        if ram:
            trace.write(f"{frame-1} {read(0xD51B):03X} {read(0xD0A7):03X} "
                        f"{read(0xD9AA)} {read(0xD9AC)} {read(0x78,3):06X} "
                        f"{read(0x7B):04X} {read(0x76,1)}\n")
        if defer and 27090 <= frame < 27098:
            return core.A if frame>=27094 else None
        return press(frame,hero)

    captures = shots(hero)
    for k,v in (extra or {}).items():
        check(int(k) not in captures and v not in captures.values() and v.isalnum(),"Invalid extra capture")
        captures[int(k)] = v
    with open("trace.tsv","w") as trace, patch.dict(core.NATURAL,{hero:captures}), \
            patch.object(core,"button",driver), patch.object(core,"opening_state",observe):
        core.run(library,Path.cwd()/"test.sfc",r.fills()["FF"],hero)


def shots(hero):
    return {5500:"opening",**SHOTS[hero]}


def capture(folder, hero, image, *, extra=None, defer=False):
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        rom = Path(tmp)/"test.sfc"
        rom.write_bytes(image)
        library = r.CORES/"snes9x_libretro.dylib"
        args = [sys.executable,"-m","tools.field_dialogue","--worker",hero,str(library),
                json.dumps(extra),json.dumps(defer)]
        with (folder/"run.log").open("w") as out:
            subprocess.run(args,cwd=tmp,env=dict(os.environ,HOME=tmp,PYTHONPATH=str(r.ROOT)),
                           stdout=out,stderr=subprocess.STDOUT,check=True,timeout=150)
        check(rom.read_bytes()==image,"Cartridge changed")
        for path in [*rom.parent.glob("*.png"),rom.parent/"core.json",rom.parent/"trace.tsv"]:
            path.rename(folder/path.name)
    (folder/"image.sha256").write_text(r.sha(image)+"\n")
    print(folder.name,flush=True)


def images():
    from . import plus, shop_prompts
    expanded = plus.build(expanded=True)
    menus = shop_prompts.build(weapons=True)
    check(menus[2]["parent"]==expanded[2]["sha256"],"Wrong parent")
    return menus,dict(pilot=compatibility.images(expanded)["ending"],
                      expanded=expanded[1],menus=menus[1])


def run(root, carts, heroes):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(capture,root/(hero+"-"+label),hero,image)
                for hero in heroes for label,image in carts.items()]
        for job in jobs:
            job.result()


# The active script can be different from the last event selected at D51B.
LINES = {"61063":("852",16,167),"61089":("852",16,167),"61192":("853",96,151),
         "61876":("85A",48,31),"61709":("859",48,31),"61751":("859",16,79)}
FIGHTS = {"julian":(10953,24944,25393),"khalid":(9559,22693,23143)}
FINISH = {"julian":("B3E","253"),"khalid":("85A","262"),"mikhail":("B3B","262")}


def parse(folder,hero):
    states = {}
    for line in (folder/"trace.tsv").read_text().splitlines():
        tick,event,scene,x,y,pc,end,active = line.split()
        check(int(tick)==5500+len(states),"Incomplete field observation")
        states[int(tick)] = (event,scene,int(x),int(y),pc,end,int(active))
    check(len(states)==max(shots(hero))-5500,"Truncated trace")
    return states


def transitions(states):
    previous = None
    for tick,state in states.items():
        key = state[:2]
        if key!=previous:
            yield tick,*key
            previous = key


def route_check(hero,old,new):
    """Compare every event and map change, accounting for one observed late press."""
    changes = list(transitions(old))
    if hero=="julian":
        late = [(27259,"854","253"),(27494,"B35","253"),(27497,"B3A","253"),(27501,"B3E","253")]
        check(changes[-4:]==late,"Unexpected pilot transition after Julian")
        changes[-4:] = [(t-(30 if i==0 else 31),e,m) for i,(t,e,m) in enumerate(late)]
        for states,first,last in ((old,27088,27120),(new,27087,27090)):
            check([t for t,s in states.items() if s[4]=="FC2A40"]==list(range(first,last+1)),
                  "Changed Julian live-name pause")
    check(changes==list(transitions(new)),"Changed map or event selection")
    for states in (old,new):
        check(states[max(states)][:2]==FINISH[hero],"Wrong field destination")
        if hero in FIGHTS:
            exit_tick,won,arrival = FIGHTS[hero]
            check(states[exit_tick][:4]==("84E","250",712,39) and
                  states[won][:2]==("B42","250") and states[arrival][:2]==("852","24E"),
                  "Forest exit, Garuda or camp changed")
            check(all(states[t][0]=="B49" for t in range(WALK[hero],exit_tick)),
                  "Unexpected forest encounter")


def compare(root,hero,build,carts):
    folders = [root/(hero+"-"+v) for v in VERSIONS]
    old,new,menus = folders
    expected = {str(t):name for t,name in shots(hero).items()}
    for folder,version in zip(folders,VERSIONS):
        check((folder/"image.sha256").read_text().strip()==r.sha(carts[version]),"Wrong cartridge")
        data = json.loads((folder/"core.json").read_text())
        check(data["core"]=="Snes9x" and data["route"]==hero and data["captures"]==expected
              and data["state"].keys()==expected.keys() and data["frames"]==max(shots(hero))
              and all(s["hero"]==HEROES[hero][1] for s in data["state"].values()),"Wrong route")
        check({p.stem for p in folder.glob("*.png")}==set(expected.values()),"Missing field screenshots")
    for path in ["trace.tsv","core.json",*(name+".png" for name in expected.values())]:
        check((new/path).read_bytes()==(menus/path).read_bytes(),f"Menu cartridge changed {hero} {path}")
    pilot,trial = parse(old,hero),parse(new,hero)
    route_check(hero,pilot,trial)
    lines = {}
    for tick,name in shots(hero).items():
        picture = new/(name+".png")
        same = picture.read_bytes()==(old/picture.name).read_bytes()
        if name not in LINES:
            check(same,"Changed field screenshot "+name)
            continue
        event,left,top = LINES[name]
        item, = [i for i in build[3][event]["passages"] if str(i["line"])==name]
        source = 0xC00000+int(item["stop"],16)
        bounds = build[2]["events"][event]
        target = int(bounds["start"],16)+item["relative"]+len(bytes.fromhex(item["payload"]))
        for states,pc in ((pilot,source),(trial,target)):
            e,m,x,y,cursor,limit,active = states[tick]
            scene = ("24F",560,216) if event=="853" else ("24E",248,168)
            retained = "85A" if event=="859" else event
            check((m,x,y)==scene and e==retained and active==1 and int(cursor,16)==pc,
                  "Wrong camp pause "+name)
        check(not same and trial[tick][5]==bounds["end"][2:],"Wrong script limit or untranslated page")
        ink = compatibility.find_ink(picture,"snes9x",item)
        check(ink[:2]==(left,top),"Unexpected window placement")
        lines[name] = dict(frame=tick,event=event,ink=ink)
    return dict(lines=lines,frames=len(trial),screens=len(expected))


def gallery(root,report):
    out = ['<!doctype html><meta charset="utf-8"><title>Forest and camp</title>',
           '<style>body{max-width:1050px;background:#161d23;color:#f4efdf;margin:auto;font:18px system-ui}'
           'img{width:49%;image-rendering:pixelated}h2{color:#f6cf84}p{line-height:1.5}</style>',
           '<h1>Forest and war camp</h1><p>Pilot on the left and menu preview on the right. '
           'The expanded preview matches the right side at every capture. All paths start at power-on.</p>']
    shown = set()
    for hero in ("julian","khalid","mikhail"):
        out.append("<h2>"+hero.title()+"</h2>")
        for tick,name in shots(hero).items():
            if name=="opening" or name in shown and name in LINES:
                continue
            shown.add(name)
            title = "Line "+name+" · event "+report[hero]["lines"][name]["event"] if name in LINES else name.title()
            out.append(f"<h3>{escape(title)} · frame {tick}</h3>")
            for version in ("pilot","menus"):
                photo = root/(hero+"-"+version)/(name+".png")
                out.append(f'<img alt="{hero} {version} {name}" src="{escape(os.path.relpath(photo,r.WORK))}"> ')
    (r.WORK/"field-dialogue-review.html").write_text("\n".join(out)+"\n")


def verify(root,build,carts):
    report = {hero:compare(root,hero,build,carts) for hero in HEROES}
    check(set().union(*(s["lines"] for s in report.values()))==LINES.keys(),"Missing camp reply")
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    gallery(root,report)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--recheck",type=Path)
    args = ap.parse_args()
    build,carts = images()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="field-dialogue-",dir=r.WORK))
    if not args.recheck:
        run(root,carts,HEROES)
    print(root, verify(root,build,carts))


if __name__=="__main__":
    if sys.argv[1:2]==["--worker"]:
        worker(sys.argv[2],Path(sys.argv[3]),json.loads(sys.argv[4]),json.loads(sys.argv[5]))
    else:
        main()
