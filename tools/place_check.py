"""Exercise both location paths for all 256 byte values in Mesen."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile
from . import places, regression as r, shop_prompts
from .remaster import check


def capture(folder,image):
    folder.mkdir(parents=True)
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"places.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_POWER=str(r.POWER),
                   RS_BUSINESS=str(r.TEST/"places.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=180",target,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=200,check=True)
        check(target.read_bytes()==image,"Changed test cartridge")
    (folder/"image.sha256").write_text(r.sha(image))


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        tasks = [pool.submit(capture,root/key,cart) for key,cart in (("control",base),("trial",image))]
        for task in tasks:
            task.result()


def verify_rows(old,new,labels):
    check(len(old)==len(new)==256*640,"Incomplete place sweep")
    for i,text in enumerate(labels):
        cell = new[i*640:(i+1)*640]
        check(cell[::2]==shop_prompts.cell_data(text,10,1) and not any(cell[1::2]),
              f"Changed place tiles at slot {i}")
    for index in (places.PALACE,*range(len(labels),256)):
        start = 640*index
        check(old[start:start+640]==new[start:start+640],f"Changed native reader at {index}")


def verify(root,base,image):
    from PIL import Image, ImageChops
    from . import field_check
    labels = places.names(image)
    control,trial = root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"image.sha256").read_text()==r.sha(cart),"Wrong location cartridge")
        check(r.read_trace(folder)==[(0,"sram","8192"),(7897,"party","57"),(7897,"party-done","256"),
              (7960,"shot","57"),(8140,"shot","57"),(8166,"file","57"),(8166,"file-done","256"),
              (8260,"shot","57"),(8406,"redraw","57"),(8530,"shot","57"),(8530,"done","8530")],
              "Place sweep missed a reader or retained a synthetic ID")
    for key in ("party.bin","file.bin"):
        verify_rows((control/key).read_bytes(),(trial/key).read_bytes(),labels)
    for frame,x,y,slot in ((7960,352,350,60),(8140,320,110,60),(8260,320,110,60),(8530,320,206,59)):
        a,b = [Image.open(folder/f"{frame}.png").convert("RGB") for folder in (control,trial)]
        check(a.size==b.size==(512,448),"Wrong location screen resolution")
        field_check.lettering(b,x,y,labels[slot],1,10)
        if frame==8530:
            field_check.lettering(b,320,110,labels[places.PALACE],1,10)
        diff = ImageChops.difference(a,b)
        diff.paste(0,(x,y,x+160,y+32))
        # The portrait alternates poses and the play-time colon blinks.
        if frame!=7960:
            for box,known in (((48,62,96,142),{"b85e7d1322b6888c","0afe2fd47b309e71"}),
                              ((400,78,480,110),{"9d24a28e6ade73c5","bf01af847644e771"})):
                if diff.crop(box).getbbox():
                    check(all(r.sha(im.crop(box).tobytes())[:16] in known for im in (a,b)),
                          f"Changed save animation at {frame}")
                    diff.paste(0,box)
        check(diff.getbbox() is None,f"Changed surrounding pixels at {frame} {diff.getbbox()}")
    return dict(names=len(labels),fallbacks=256-len(labels),readers=2,rows=512,screens=4)
