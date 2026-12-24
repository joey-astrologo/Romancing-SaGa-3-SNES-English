"""Controller-only Julian battle and slot-one compatibility for English names."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import core_boot as core, regression as r, savegame
from .remaster import check

ENGLISH_DELETE = ("juniper","elm")
PROPORTIONAL = ("maple","willow","birch","aspen","linden","spruce","alder","hazel","rowan",*ENGLISH_DELETE)
FIELD_VERSIONS = ("field","atlas","relay","harbor","summit","ridge","vale","brook","grove","cedar",*PROPORTIONAL)
ABC = "e6e7e85050505050"
KANA = "5152535050505050"
SHOTS = {578:"refused",618:"empty",690:"profile",9400:"woods",10160:"player",10250:"ellen"}
SLOTS = {"abc":ABC,"kana":KANA}
# Field encounters the wolves later after entering ABC. Retain both
# original sample times, then continue to Khalid and Julian's turns.
FIELD_SHOTS = {**SHOTS,10160:"approach",10250:"transition",10500:"khamsin",10600:"player"}


# Six English deletions instead of four change the encounter roll on this
# controller route. Sample Julian's actual turn and compare both ROM sizes.
ENGLISH_SHOTS={578:"refused",618:"empty",690:"profile",9400:"woods",
               10010:"approach",10160:"transition",10360:"ready",10460:"player"}


def live(shots=SHOTS,*,english=False,tavern_hold=None,arrival=False):
    # Run in a new libretro process with a blank slot. Only observe WRAM.
    standard = core.button
    sample = core.opening_state

    def controller(frame,route):
        if arrival and 8430<=frame<8730:
            return None
        back = 0
        seq = (core.DOWN,core.A,back,back,back,back,core.A,core.RIGHT,core.A,
               core.RIGHT,core.A,core.START,core.START)
        if english and 580<=frame<620:
            return back if (frame-580)%6<3 and frame<616 else None
        if 560<=frame<690:
            return seq[(frame-560)//10] if frame%10<3 else None
        if 1200<=frame<1650:
            return core.A if frame%4==0 else None
        return standard(frame,"field-julian")

    def read(ram):
        return dict(sample(ram),player=ctypes.string_at(ram+0xF300,8).hex())

    with patch.dict(core.NATURAL,{"live":shots}),patch.object(core,"button",controller), \
            patch.object(core,"opening_state",read):
        core.run(Path(sys.argv[1]),Path.cwd()/"test.sfc",savegame.BLANK,"live",tavern_hold=tavern_hold)


def battle(folder,image,*,field=False,english=False,tavern_hold=None,arrival=False):
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)
        (path/"test.sfc").write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([sys.executable,"-m","tools.player_check",r.CORES/"snes9x_libretro.dylib",
                            *(["--field"] if field else []),*(["--english"] if english else []),
                            *(["--arrival"] if arrival else []),
                            *([str(tavern_hold)] if tavern_hold is not None else [])],
                           cwd=tmp,env=dict(os.environ,HOME=tmp,PYTHONPATH=str(r.ROOT)),
                           stdout=log,stderr=subprocess.STDOUT,timeout=180,check=True)
        check((path/"test.sfc").read_bytes()==image,"Battle ROM changed")
        for file in [path/"core.json",*path.glob("*.png")]:
            file.replace(folder/file.name)
    (folder/"image.sha256").write_text(r.sha(image))


def run(root,commands,image,*,field=False,english=False,tavern_hold=None,arrival=False):
    from . import name_entry
    legacy = root/"legacy"
    legacy.mkdir()
    name_entry.save_trial(legacy,commands)
    # Import both actual controller-entered saves on each core.
    def restart(pair):
        key,reader = pair
        seed = (root/("legacy" if key=="kana" else "names")/"save/final.srm").read_bytes()
        dest = root/f"{key}-{reader}"
        dest.mkdir()
        (dest/"initial.srm").write_bytes(seed)
        r.launch_core(dest,image,reader,seed,"load")
        (dest/"image.sha256").write_text(r.sha(image))

    with ThreadPoolExecutor(4) as pool:
        worker = pool.submit(battle,root/("live-field" if field else "live"),image,field=field,
                             english=english,tavern_hold=tavern_hold,arrival=arrival)
        list(pool.map(restart,[(k,c) for k in SLOTS for c in r.LIBRETRO]))
        worker.result()


def letters(path,x0,y0,text,core_name="snes9x",*,proportional=False):
    """Check either the original fixed cells or proportional Bold in the full field."""
    from PIL import Image
    from . import batch, latin
    with Image.open(path) as shot:
        check(shot.size==(512,224),"Wrong menu resolution")
        image = shot.convert("RGB")
    if proportional:
        expected = {(x-1,y) for x,y in latin.compose(text,batch.FONT)[0]}
    else:
        expected = set()
        for i,char in enumerate(text):
            points,width = latin.letter(char,batch.FONT)
            expected.update((16*i+9-width+x*2+j,y) for x,y in points for j in (0,1))
    check(pixels(image,x0,y0,core_name)==expected,f"Wrong name pixels in {path}")


def pixels(image,x0,y0,reader):
    # bsnes blends adjacent columns. At each edge, exactly one of the
    # two pixels has ink. The row starts with a blank column on its left.
    # Load slots have a plain background. The menu and active file
    # use a patterned background with three additional edge colors.
    edges = {(75,75,56)}
    patterned = y0 in (23,39)
    if patterned:
        edges.update(((75,66,38),(87,87,75),(56,56,23)))
    ink = set()
    for y in range(16):
        previous = False
        for x in range(128):
            color = image.getpixel((x0+x,y0+y))
            if reader=="bsnes":
                if color in edges:
                    previous = not previous
                else:
                    background = color==(181,173,148) or (patterned and min(color[:2])>=132)
                    check(color==(2,2,2) if previous else background,"Invalid blended name pixel")
            else:
                previous = color==(8,8,8)
            if previous:
                ink.add((x,y))
    return ink


def verify_battle(folder,image,*,field=False,english_headers=False,proportional=False,english=False):
    shots = ENGLISH_SHOTS if english else FIELD_SHOTS if field else SHOTS
    check((folder/"image.sha256").read_text()==r.sha(image),"Wrong live battle cartridge")
    report = json.loads((folder/"core.json").read_text())
    check(report["core"]=="Snes9x" and report["route"]=="live" and report["frames"]==max(shots)
          and report["captures"]=={str(k):v for k,v in shots.items()},"Changed Julian inputs")
    states = report["state"]
    original = image[0x3D1480:0x3D1488].hex()
    check([states[str(t)]["player"] for t in shots]==[original,"50"*8]+[ABC]*(len(shots)-2),
          "Mixed prefix accepted or committed name changed")
    letters(folder/"profile.png",368,23,"ABC",proportional=proportional)
    if field:
        from PIL import Image
        historical=(
            ("approach","e789a5886763e5ba084002a43f66e062c09ab634dc5b8b3f48290326bb13b746"),
            ("transition","2cbbeef1249170a43854962fa5b19fba628470c70beb9ce23e15a0f05cb891f2"),
            ("khamsin","2fec807f3cea5d8581a7d9a70bd87a8d5c2a2784ba7bce874f18143aac76ffa2"),
            ("player","75d675d3034d9c82909f870529e7fb2e588ece70f4d466623f228c967da6359c"))
        edited=(
            ("approach","7f5d675280e1af9ae9002f7c67c88558ddf66960cfad901ef1d5fbf957db82d4"),
            historical[1],
            ("ready","4f464b0c3bf30b87182fbaaf0507e602fa404c4b8cdcd9b3cdb29bcdf44224c8"),
            ("player","30f112a21c51af114368d99974ad695d84cdb825a20db06cfd721568835d8975"))
        for key,digest in edited if english else historical:
            # In the ABC run, Khalid's header changes before the player acts.
            # Both full-screen hashes differ only inside x31..85, y7..21.
            if key=="khamsin" and english_headers:
                digest = "0b858994b26eff9bedd6689440a82777d7f257dbb6e76ab18cede4406d0a0379"
            with Image.open(folder/(key+".png")) as shot:
                check(r.sha(shot.convert("RGB").tobytes())==digest,"Changed ABC encounter at "+key)
    from . import battle_names
    ink,outline,_,cells = battle_names.layout("ABC")
    screen = battle_names.opaque(folder/"player.png")
    expected = {(x,y):tone for points,tone in ((ink,1),(outline,2)) for x,y in points}
    observed = {(x-32,y-7):tone for (x,y),tone in screen.items() if 32<=x<32+16*cells and 7<=y<23}
    check(expected==observed,"Changed battle name from live keyboard")
    return dict(hero="Julian",name="ABC",frame=10460 if english else 10600 if field else 10160,ink=len(ink))


def verify(root,image,*,version="multibank"):
    from PIL import Image, ImageChops
    for file,x,y in (("save/menu",112,23),("save/saved",96,39),("save/saved",96,87),
                     ("load/load",96,87)):
        letters(root/"names"/(file+".png"),x,y,"ABC",proportional=version in PROPORTIONAL)
    # Reference kana come directly from the older Commands game.
    with Image.open(root/"legacy/load/load.png") as im:
        original = pixels(im.convert("RGB"),96,87,"snes9x")
    check(len(original)==75,"Unexpected Japanese reference")
    for key,name in SLOTS.items():
        src = root/("names" if key=="abc" else "legacy")
        seed = (src/"save/final.srm").read_bytes()
        writer = json.loads((src/"save/core.json").read_text())
        check(len(seed)==8192 and writer["state"]["9850"]["name"]==name
              and writer["sram"]=={"9740":r.sha(savegame.BLANK),"9850":r.sha(seed)}
              and (src/"load/initial.srm").read_bytes()==seed==(src/"load/final.srm").read_bytes(),
              "Wrong custom slot writer")
        for reader in r.LIBRETRO:
            dest = root/f"{key}-{reader}"
            control = root/"saves"/f"{reader}-load-{reader}-{version}-{version}"
            check((dest/"image.sha256").read_text()==r.sha(image)
                  and (dest/"initial.srm").read_bytes()==seed==(dest/"final.srm").read_bytes(),
                  "Unexpected save import")
            expected = json.loads((control/"core.json").read_text())
            for state in expected["state"].values():
                state["name"] = name
            check(json.loads((dest/"core.json").read_text())==expected,"Changed restored game state")
            for shot in savegame.READ.values():
                if shot!="load":
                    check((dest/(shot+".png")).read_bytes()==(control/(shot+".png")).read_bytes(),
                          "Changed gameplay after Continue")
            with Image.open(dest/"load.png") as a,Image.open(control/"load.png") as b:
                actual = a.convert("RGB")
                diff = ImageChops.difference(actual,b.convert("RGB"))
                diff.paste((0,0,0),(96,87,224,103))
                check(diff.getbbox() is None,"Changed slot pixels outside name")
                if key=="kana":
                    check(pixels(actual,96,87,reader)==original,"Changed original kana")
                else:
                    letters(dest/"load.png",96,87,"ABC",reader,proportional=version in PROPORTIONAL)
    field = version in FIELD_VERSIONS
    return dict(imports=len(SLOTS)*len(r.LIBRETRO),
                battle=verify_battle(root/("live-field" if field else "live"),image,field=field,
                                     english=version in ENGLISH_DELETE,proportional=version in PROPORTIONAL,
                                     english_headers=version in ("grove","cedar",*PROPORTIONAL)))


if __name__=="__main__":
    live(ENGLISH_SHOTS if "--english" in sys.argv else FIELD_SHOTS if "--field" in sys.argv else SHOTS,english="--english" in sys.argv,
         tavern_hold=int(sys.argv[-1]) if sys.argv[-1].isdigit() else None,arrival="--arrival" in sys.argv)
