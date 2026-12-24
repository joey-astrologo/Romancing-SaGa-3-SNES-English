"""Save Julian's forest party and restart in a fresh Snes9x process."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import core_boot as core
from .remaster import check


def worker(library,route):
    original,sample = core.button,core.save_state

    def controller(frame,mode):
        if mode=="save":
            if frame<9360:
                return original(frame,"field-julian")
            return original(frame,mode)
        if frame<400:
            return original(frame,mode)
        return core.SELECT if 810<=frame<814 else None

    def state(ram):
        return dict(sample(ram),place=ctypes.c_ubyte.from_address(ram+0xF30E).value,
                    members=ctypes.c_ubyte.from_address(ram+0xF319).value)

    with patch.object(core,"button",controller),patch.object(core,"save_state",state), \
         patch.object(core,"LOAD_SHOTS",{295:"load",680:"restored",970:"reopened"}):
        core.run(library,Path("test.sfc").resolve(),Path("initial.srm").read_bytes(),route)


def capture(folder,cart,seed,route):
    from . import regression as r
    folder.mkdir(parents=True)
    (folder/"initial.srm").write_bytes(seed)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)
        (path/"initial.srm").write_bytes(seed)
        target = path/"test.sfc"
        target.write_bytes(cart)
        with (folder/"run.log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.forest_save",r.CORES/"snes9x_libretro.dylib",route],
                           cwd=path,env=dict(os.environ,HOME=tmp,PYTHONPATH=str(r.ROOT)),
                           stdout=log,stderr=log,check=True,timeout=180)
        check(target.read_bytes()==cart,"Changed forest cartridge")
        for item in [path/"core.json",path/"final.srm",*path.glob("*.png")]:
            item.replace(folder/item.name)
    (folder/"image.sha256").write_text(r.sha(cart))


def roundtrip(root,image):
    from . import regression as r
    capture(root/"save",image,r.fills()["FF"],"save")
    capture(root/"load",image,(root/"save/final.srm").read_bytes(),"load")


def replay(root,base,image):
    for key,cart in (("forest-control",base),("forest-save",image)):
        roundtrip(root/key,cart)


def verify(root,base,image):
    from PIL import Image,ImageChops
    from . import regression as r, slot_check
    seed = r.fills()["FF"]
    control,trial = root/"forest-control",root/"forest-save"
    sram = (control/"save/final.srm").read_bytes()
    check(len(sram)==8192 and sram!=seed,"Missing forest save")
    check(r.sha(sram)=="2b63ad93613334876b1b147e1fa076b64fc322c8eb09518e79eb8aa65045b366",
          "Changed forest save data")
    for side,cart in ((control,base),(trial,image)):
        for route,frames in (("save",9980),("load",1755)):
            folder = side/route
            check((folder/"image.sha256").read_text()==r.sha(cart),"Wrong forest cartridge")
            check((folder/"initial.srm").read_bytes()==(seed if route=="save" else sram)
                  and (folder/"final.srm").read_bytes()==sram,"Incorrect forest restart data")
            game = json.loads((folder/"core.json").read_text())
            check(game["core"]=="Snes9x" and game["route"]==route and game["frames"]==frames
                  and game==json.loads((control/route/"core.json").read_text()),"Changed forest session")
            if route=="save":
                check(game["sram"]=={"9740":r.sha(seed),"9850":r.sha(sram)},"Unexpected write time")
            expected = {"9415","9850"} if route=="save" else {"680","1450","1670","1755"}
            check(set(game["state"])==expected,"Missing forest samples")
            for row in game["state"].values():
                check((row["hero"],row["name"],row["place"],row["members"],row["hp"])==
                      (0,"a6a982ae50505050",80,6,75),"Wrong party after reload")
    shots = {"save/before":None,"save/menu":(352,175),"save/slots":(320,55),
             "save/saved":(320,55),"load/load":(320,103),"load/restored":None,
             "load/reopened":(352,175)}
    for name,box in shots.items():
        a,b = [Image.open(side/(name+".png")).convert("RGB") for side in (control,trial)]
        check(a.size==b.size==((512,224) if box else (256,224)),"Wrong forest resolution")
        diff = ImageChops.difference(a,b)
        if box:
            x,y = box
            slot_check.label_pixels(b,x,y,("Sinon Woodlands",10,False))
            diff.paste(0,(x,y,x+160,y+16))
        check(diff.getbbox() is None,f"Changed forest pixels at {name}")
    return dict(place=80,members=6,sha256=r.sha(sram),screens=len(shots))


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2])
