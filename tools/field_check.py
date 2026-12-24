"""Controller navigation, locked Save and all 32 formation slots in Mesen."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops
from . import batch, field_menu as field, latin, regression as r, shop_prompts
from .remaster import check


def capture(root,image,case):
    folder = root/str(case)
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        cart=Path(tmp)/"field.sfc"
        cart.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"field_menu.lua"))
        script="opening.lua"
        if case!="natural":
            script="party_names_case.lua"
            env.update(RS_PARTY_STATE=str(root/"natural/field.mss"),RS_PARTY_ACTOR="7",
                       RS_PARTY_NAME="8791a99650505050")
            if case=="locked":
                env["RS_LOCKED"]="1"
            else:
                env["RS_FORMATION"]=str(case)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=180",cart,r.TEST/script],
                           env=env,cwd=tmp,stdout=log,stderr=log,timeout=190,check=True)
        check(cart.read_bytes()==image,"Changed field cartridge")
    (folder/"image.sha256").write_text(r.sha(image))


def replay(root,base,image,jobs=3):
    root=Path(root).resolve()
    sides=((root/"control",base),(root/"trial",image))
    with ThreadPoolExecutor(jobs) as pool:
        for folder,cart in sides:
            folder.mkdir(parents=True)
        for cases in (("natural",),("locked",*range(32))):
            tasks=[pool.submit(capture,folder,cart,key) for key in cases for folder,cart in sides]
            for job in tasks:
                job.result()


def lettering(image,x0,y0,text,offset,cells):
    points = latin.compose(text,batch.FONT)[0] if text else ()
    expected = {(x+offset-1,y*2+j) for x,y in points for j in (0,1)}
    crop = image.crop((x0,y0,x0+16*cells,y0+32))
    actual = {(i%crop.width,i//crop.width) for i,c in enumerate(crop.getdata()) if c==(8,8,8)}
    check(actual==expected,f"Wrong {text or 'blank'} field at {x0},{y0}")


def compare_screen(old,new,name,row,locked):
    check(old.size==new.size==(512,448),"Wrong field resolution")
    diff = ImageChops.difference(old,new)
    for x,y,text,offset in field.fields():
        x,y = 16*x,16*y-2
        lettering(new,x,y,None if locked and text=="Save" else text,offset,4)
        diff.paste(0,(x,y,x+64,y+32))
    if name:
        lettering(new,352,318,name,1,10)
        diff.paste(0,(352,318,512,350))
    hand = new.crop((262,60+32*row,274,74+32*row))
    check(r.sha(hand.tobytes())[:16]=="f1746ab08e48670c",f"Missing arrow at row {row}")
    portrait = (64,32,96,96)
    if diff.crop(portrait).getbbox():
        # The protagonist animates independently of direction inputs.
        poses = {"297f5b2bfa6824de","7fb45b343e3843ed","0eb5aba109a11f4c",
                 "2d84f62db35aa655","69052bf112a6c7e1","a484c56d75016f12"}
        check(all(r.sha(im.crop(portrait).tobytes())[:16] in poses for im in (old,new)),
              "Unrecognized field portrait")
        diff.paste(0,portrait)
    check(diff.getbbox() is None,f"Changed adjacent pixels at {diff.getbbox()}")


def verify_case(a,b,case,name):
    locked = case=="locked"
    index = case if isinstance(case,int) else 31
    route = ((0,1,2,3,4,5,6,0,1,0) if locked else
             (0,1,2,3,4,5,6,7,0,7) if case=="natural" else (0,))
    old,new = r.read_trace(a),r.read_trace(b)
    check(old[3]==(7899,"layout","1280 0100 0013") and new[3]==(7899,"layout","1280 0B00 00D1")
          and old[:3]==new[:3] and old[4:]==new[4:],"Changed field timeline")
    check(new[1:3]==[(7890,"menu",f"{int(locked)} {index}"),(7897,"formation",str(index*10))],
          "Wrong formation source")
    check(new[0]==((0,"sram","8192") if case=="natural" else (7800,"fixture","07 8791a99650505050 -")),
          "Changed field fixture")
    glyphs = (b/"formation.bin").read_bytes()
    check(len(glyphs)==640,"Incomplete formation")
    if name:
        check(glyphs[::2]==shop_prompts.cell_data(name,10,1) and not any(glyphs[1::2]),
              "Changed formation tiles")
    else:
        check(glyphs==(a/"formation.bin").read_bytes(),"Unmatched formation changed")
    commands = (b/"commands.bin").read_bytes()
    expected = b"".join(shop_prompts.cell_data(text,4,offset) for _,_,text,offset in field.fields())
    check(commands[::2]==expected and not any(commands[1::2]),"Incorrect command tiles")
    for i,row in enumerate(route):
        frame=7960+30*i
        check(new[4+i]==(frame,"cursor",f"{row} {int(locked)} {index} 7 100 1"),"Changed selection")
        with Image.open(a/f"{frame}.png") as left,Image.open(b/f"{frame}.png") as right:
            compare_screen(left.convert("RGB"),right.convert("RGB"),name,row,locked)
    if len(route)>1:
        check(new[-2:]==[(8400,"cursor",f"{route[-1]} 255 31 7 100 0"),(8400,"done","8400")],
              "Changed return to field")
        # The small wall light animates after the menu closes. Pin the
        # three phases seen in the Roster and control recordings.
        with Image.open(a/"8400.png") as left,Image.open(b/"8400.png") as right:
            box = (85,84,91,91)
            poses = {"27fc462e60c1497a","8aab59dce1eece31","9ee72bf385bfc04c"}
            rooms = [im.convert("RGB") for im in (left,right)]
            check(all(im.size==(256,224) and r.sha(im.crop(box).tobytes())[:16] in poses
                      for im in rooms),"Unknown room animation")
            diff = ImageChops.difference(*rooms)
            diff.paste(0,box)
            check(diff.getbbox() is None,"Changed room after menu close")
    else:
        check(new[-1]==(7960,"done","7960"),"Incomplete formation preview")
    return len(route)+int(len(route)>1)


def verify(root,base,image):
    names = field.formations(image)
    screens = 0
    for case in ("natural","locked",*range(32)):
        dirs = [root/side/str(case) for side in ("control","trial")]
        for folder,cart in zip(dirs,(base,image)):
            check((folder/"image.sha256").read_text()==r.sha(cart)
                  and (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong menu capture")
        name = names[case if isinstance(case,int) else 31]
        screens += verify_case(*dirs,case,name)
    return dict(screens=screens,commands=len(field.COMMANDS),locked_commands=len(field.COMMANDS)-1,
                formations=32-names.count(None),fallbacks=names.count(None))
