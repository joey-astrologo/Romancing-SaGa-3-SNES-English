"""English names and occupations on both opening roster pages."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops
from . import batch, creation_labels as prompt, creation_profile as profile
from . import latin, name_entry, party_names, player_check, regression as r, shop_prompts, status_panel
from .remaster import check

REPLACEMENTS={}
NAME=0x59CAD
TITLE=0x59CD4
CODE=0x3FFA03
TIMING=0x3FFB00
DATA=0x3FFC00
ROSTER=0x3E961B
TITLES=(0,0,2,1,0,0,3,4)
DELAYS=(12,7)


def edits(image):
    native=r.rom_bytes()
    check(image[0x59C95:0x59CD9]==native[0x59C95:0x59CD9],"Changed roster readers")
    check(image[ROSTER:ROSTER+32]==native[ROSTER:ROSTER+32],"Changed selection records")
    check(image[0x3D1480:0x3D14C0]==native[0x3D1480:0x3D14C0],"Changed default names")
    names=status_panel.titles(image)
    for pos,data in status_panel.pack(names)[:3]:
        check(image[pos:pos+len(data)]==data,"Changed title graphics")
    for i,(actor,title) in enumerate(zip(prompt.ACTORS,TITLES)):
        check(image[ROSTER+4*i+1]==actor and image[ROSTER+4*i+3]==title,"Unexpected roster order")
        check(latin.compose(names[title],batch.FONT)[1]-2<=112,"Roster title too long")
    graphics=b"".join(shop_prompts.cell_data(name,4,0)for name in party_names.NAMES)
    code=name_entry.assemble("creation_vale")
    check(CODE+len(code)<=TIMING and code[0x3D:0x3F]==b"\x85\x0a","Roster renderer drift")
    chunks=[(CODE,code),(TIMING,struct.pack("<2H",*DELAYS)),(DATA,graphics)]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied roster storage")
    return [(NAME,bytes.fromhex("22 03 FA FF EA")),(TITLE,bytes.fromhex("22 40 FA FF EA")),*chunks]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def capture(folder,image,index):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed boot fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"roster.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        script="creation_labels.lua"
        if index==9:
            script="name_entry.lua"
            env.update(RS_NAME_CASE="wide",RS_NAME_DISPATCH="early")
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_CREATION=str(index),
                   RS_BUSINESS=str(r.TEST/"creation_vale.lua"),RS_DRIVER=str(r.TEST/script))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=140",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=150,check=True)
        check(target.read_bytes()==image,"Changed roster cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    for side in ("control","trial"):
        (root/side).mkdir()
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/side/key,cart,i)
              for i,key in enumerate((*prompt.ROUTES,"wide"))
              for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()
    profile.seeds(root,base,image)


def lettering(screen,left,top,width,text):
    actual={(x,y)for x in range(width)for y in range(32)
            if screen.getpixel((x+left,y+top))==(8,8,8)}
    expected={(x-1,2*y+dy)for x,y in latin.compose(text,batch.FONT)[0]for dy in (0,1)}
    check(actual==expected,f"Changed roster text {text} at {left},{top}")


def compare_page(old,new,shot,first,titles):
    before,after=[status_panel.screenshot(side,shot)for side in (old,new)]
    diff=ImageChops.difference(before,after)
    for row in range(4):
        slot=first+row
        name=party_names.NAMES[prompt.ACTORS[slot]]
        title=titles[TITLES[slot]]
        for left,top,width,text in ((112,110+64*row,80,name),(128,142+64*row,112,title)):
            lettering(after,left,top,width,text)
            diff.paste((0,0,0),(left,top,left+width,top+32))
    if shot in ("walk816","walk840"):
        # The fourth portrait changes step here. Compare with the same
        # actor at the current or immediately adjacent control sample.
        tick=int(shot[4:])
        box=(48,300,88,362)
        check(any(status_panel.screenshot(old,f"walk{t}").crop(box).tobytes()==after.crop(box).tobytes()
                  for t in (tick-4,tick,tick+4)),"Changed roster walking pose")
        diff.paste((0,0,0),box)
    check(diff.getbbox() is None,f"Changed pixels outside roster labels on {shot}: {diff.getbbox()}")


def rows(folder,count,titles):
    check(len(list(folder.glob("row*.bin")))==count,"Unexpected number of roster transfers")
    for i in range(count):
        slot=i%8
        name=party_names.NAMES[prompt.ACTORS[slot]]
        title=titles[TITLES[slot]]
        expected=status_panel.tiles(name,8)+status_panel.tiles(title,8)
        check((folder/f"row{i+1:02}.bin").read_bytes()==expected,f"Wrong roster buffer for {name}")


def verify_custom(old,new):
    trace=r.read_trace(new)
    check(trace==r.read_trace(old) and trace[-1]==(2640,"done","2640"),"Changed custom-name route")
    name_entry.check_letters(new/"1370.png","W"*8,112,30)
    name_entry.check_row(new/"2330.png","W"*8,16,135)
    check((old/"1370.png").read_bytes()==(new/"1370.png").read_bytes(),"Changed custom profile")
    def frame(folder,tick):
        with Image.open(folder/f"{tick}.png") as shot:
            return shot.convert("RGB")
    a,b=frame(old,2330),frame(new,2330)
    diff=ImageChops.difference(a,b)
    box=(152,170,160,175)
    check(any(frame(old,t).crop(box).tobytes()==b.crop(box).tobytes() for t in (2310,2330,2340)),
          "Changed dialogue advance arrow")
    diff.paste((0,0,0),box)
    check(diff.getbbox() is None,"Changed custom-name dialogue")


def verify_decline(old,new,titles):
    a,b=[status_panel.screenshot(side,"no")for side in (old,new)]
    diff=ImageChops.difference(a,b)
    box=(48,16,80,90)
    check(any(status_panel.screenshot(old,f"pose{t}").crop(box).tobytes()==b.crop(box).tobytes()
              for t in range(740,777,4)),"Changed Katarina walking pose")
    diff.paste((0,0,0),box)
    check(diff.getbbox() is None,"Changed profile on No")
    for side in (old,new):
        check((side/"roster.png").read_bytes()==(side/"walk840.png").read_bytes(),"Wrong roster capture")
    for t in range(812,849,4):
        compare_page(old,new,f"walk{t}",0,titles)


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated Vale roster changes")
    titles=status_panel.titles(base)
    transfers=0
    for i,key in enumerate((*prompt.ROUTES,"wide")):
        old,new=[root/side/key for side in ("control","trial")]
        for folder,cart in ((old,base),(new,image)):
            digest=r.sha(cart)
            check((folder/"image.sha256").read_text().strip()==digest,"Wrong selection cartridge")
            if i<8:
                state=json.loads((folder/"snes9x.json").read_text())
                check(state["core"]=="Snes9x" and state["sha256"]==digest and state["frames"]==850 and
                      state["state"]=={"850":{"hero":prompt.ACTORS[i],"seed":profile.SEEDS[i]}},
                      f"Changed {key} seed")
        count=4 if i<4 else 12 if i==8 else 8
        rows(new,count,titles)
        transfers+=count
        compare_page(old,new,"opening",0,titles)
        compare_page(old,new,"selection",0 if i<4 else 4,titles)
        if key=="wide":
            verify_custom(old,new)
            continue
        trace=r.read_trace(new)
        check(trace==r.read_trace(old) and trace[0]==(0,"sram","8192") and trace[-1]==(850,"done","850"),
              f"Changed {key} confirmation timing")
        decline=key=="decline"
        check([(t,v)for t,k,v in trace if k=="seed"]==([] if decline else [(770,"4F")]),"Changed Mesen seed")
        check([(t,v)for t,k,v in trace if k=="scene"]==([] if decline else [(771,"800"),prompt.SCENES[i]]),
              "Wrong hero route")
        for shot in ("profile","no","roster") if decline else ("profile",):
            record=(new/(shot+".bin")).read_bytes()
            check(record==(old/(shot+".bin")).read_bytes() and len(record)==256,"Changed player samples")
        check((new/"profile.bin").read_bytes()[0]==prompt.ACTORS[i],"Wrong protagonist")
        check((new/"profile.png").read_bytes()==(old/"profile.png").read_bytes(),"Changed profile screen")
        check((new/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed confirmation graphics")
        if decline:
            verify_decline(old,new,titles)
    return dict(heroes=8,titles=5,decline=True,custom="WWWWWWWW",pages=2,seeds=8,rows=transfers)


def main():
    from . import ridge_build
    base=ridge_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-vale-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    player_check.battle(root/"abc",image,field=True)
    result["battle"]=player_check.verify_battle(root/"abc",image,field=True)
    print("PASS",result)


if __name__=="__main__":
    main()
