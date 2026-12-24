"""Character confirmation title, sex and defense labels with native player statistics."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess
from pathlib import Path
import struct
import tempfile

from PIL import ImageChops
from . import creation_labels as prompt, creation_profile as profile, direct_panel, name_entry
from . import batch, latin, player_check, regression as r, status_panel as panel
from .remaster import check

CALL=0x5971B
STUB=0x52AF8
CODE=0x23FA37
LAYOUT=0x23FB00
TIMING=0x23FB30
# Indexed by the lead actor ID, in the order of the Japanese name table.
DELAYS=(14,14,14,4,9,14,3,2)


def edits(image):
    check(image[CALL-4:CALL+6]==bytes.fromhex("A9 00 85 06 20 09 D2 20 55 F9"),
          "Changed profile status call")
    check(image[0x52E7F]==0x6B,"Missing C5 return")
    redraw=direct_panel.pack(image)
    check(image[direct_panel.CODE:direct_panel.CODE+len(redraw)]==redraw,"Changed party redraw")
    expander=name_entry.assemble("status_panel")
    check(image[panel.CODE:panel.CODE+len(expander)]==expander,"Changed title renderer")
    names=panel.titles(image)
    for pos,data in panel.pack(names):
        check(image[pos:pos+len(data)]==data,"Changed party graphics")
    shape=image[panel.LAYOUT:panel.LAYOUT+31]+b"\xff"
    check(tuple(field[2] for field in panel.FIELDS[:3])==(4,4,3) and shape[0::11]==b"\x11\x18\x1a",
          "Wrong profile layout")
    code=name_entry.assemble("creation_stats")
    check(len(code)==114,"Changed profile code")
    chunks=[(STUB,bytes.fromhex("22 37 FA E3 60")),(CODE,code),(LAYOUT,shape),
            (TIMING,struct.pack("<8H",*DELAYS))]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied creation storage {pos:06X}")
    return sorted([*chunks,(CALL,bytes.fromhex("20 F8 2A"))])


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def decline_capture(folder,image):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"profile.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_CREATION="8",
                   RS_BUSINESS=str(r.TEST/"creation_stats.lua"),RS_CONFIRM=str(r.TEST/"creation_labels.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=90",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=100,check=True)
        check(target.read_bytes()==image,"Changed profile cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    for side in ("control","trial"):
        (root/side).mkdir()
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(prompt.capture,root/side/key,cart,i)
              for i,key in enumerate(prompt.ROUTES[:-1])
              for side,cart in (("control",base),("trial",image))]
        jobs.extend(pool.submit(decline_capture,root/side/"decline",cart)
                    for side,cart in (("control",base),("trial",image)))
        for job in jobs:
            job.result()
    profile.custom_pair(root,base,image)
    profile.seeds(root,base,image)


def compare(old,new,key,title,sex,custom=False):
    before,after=(panel.screenshot(side,key) for side in (old,new))
    diff=ImageChops.difference(before,after)
    fields=(*panel.FIELDS[:3],(17,2,8,title),(29,2,2,sex))
    for x,y,n,text in fields:
        left,top=16*x,16*y-2
        expected={(i-1,2*j+dy) for i,j in latin.compose(text,batch.FONT)[0] for dy in (0,1)}
        actual={(i,j) for i in range(16*n) for j in range(32)
                if after.getpixel((left+i,top+j))==(8,8,8)}
        check(expected==actual,f"Changed profile {text} in {new}/{key}")
        diff.paste((0,0,0),(left,top,left+16*n,top+32))
    if custom or key=="no":
        # The portrait can be on the opposite step after a longer keyboard
        # route or a cursor move. Require a complete recorded control pose.
        box=(48,16,80,90)
        keys=("1310","1370") if custom else ("profile","no")
        poses=[panel.screenshot(old,shot).crop(box).tobytes()for shot in keys]
        check(after.crop(box).tobytes() in poses,"Changed profile portrait")
        diff.paste((0,0,0),box)
    check(diff.getbbox() is None,f"Pixels changed beyond profile text in {new}/{key}: {diff.getbbox()}")


def timing(old,new,decline,route):
    left,right=r.read_trace(old),r.read_trace(new)
    check(left[0]==(0,"sram","8192") and left[-1]==(850,"done","850"),"Incomplete setup")
    check(left[:2]==right[:2] and left[4:]==right[4:],"Changed opening timing")
    for rows in (left,right):
        check(rows[1]==(727,"list","FDFBCF 11 12C0 0440"),"Changed prompt source")
        check([(t,v)for t,k,v in rows if k=="seed"]==([] if decline else [(770,"4F")]),
              "Changed Mesen seed")
        check([(t,v)for t,k,v in rows if k=="scene"]==([] if decline else [(771,"800"),prompt.SCENES[route]]),
              "Wrong opening route")
    for index,pc,lo,hi in ((2,"C5973D",3372,3408),(3,"C59743",0,20)):
        for rows in (left,right):
            t,k,value=rows[index]
            check((t,k,value.split()[0])==(725+index,"clock",pc),"Missing creation clock")
        change=int(right[index][2].split()[1])-int(left[index][2].split()[1])
        check(lo<=change<=hi,"Unexpected prompt timing")


def verify_pair(old,new,base,image):
    names=panel.titles(base)
    for i,key in enumerate(prompt.ROUTES):
        a,b=old/key,new/key
        actor=prompt.ACTORS[i]
        decline=key=="decline"
        timing(a,b,decline,i)
        for folder,cart in ((a,base),(b,image)):
            digest=r.sha(cart)
            check((folder/"image.sha256").read_text().strip()==digest,"Wrong profile cartridge")
            check((folder/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed confirmation graphics")
            if not decline:
                state=json.loads((folder/"snes9x.json").read_text())
                check(state["core"]=="Snes9x" and state["sha256"]==digest and state["frames"]==850 and
                      state["state"]=={"850":{"hero":actor,"seed":profile.SEEDS[i]}},f"Changed {key} seed")
        for shot in ("profile","no","roster") if decline else ("profile",):
            record=(b/(shot+".bin")).read_bytes()
            check(record==(a/(shot+".bin")).read_bytes() and len(record)==256,"Changed player bytes")
            if shot=="roster":
                check((a/"roster.png").read_bytes()==(b/"roster.png").read_bytes(),"Changed return to roster")
                for tick in range(812,849,4):
                    file=f"walk{tick}.png"
                    check((a/file).read_bytes()==(b/file).read_bytes(),"Changed roster animation")
                continue
            title=(0,0,2,1,0,0,3,4,4)[i]
            sex="M" if i<4 else "F"
            check((record[0],record[2],record[3]>>6)==(actor,title,2 if sex=="M" else 1),"Wrong profile")
            compare(a,b,shot,names[title],sex)
    a,b=old/"wide",new/"wide"
    for folder,cart in ((a,base),(b,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Wrong custom cartridge")
    rows=r.read_trace(b)
    check(r.read_trace(a)==rows and rows[-1]==(2640,"done","2640"),"Changed custom route")
    name_entry.check_letters(b/"1370.png","W"*8,112,30)
    compare(a,b,"1370",names[0],"F",custom=True)
    name_entry.check_row(b/"2330.png","W"*8,16,135)
    check((a/"2330.png").read_bytes()==(b/"2330.png").read_bytes(),"Changed Sarah dialogue")
    return dict(heroes=8,titles=5,fields=5,decline=True,custom="WWWWWWWW",screens=13,seeds=8)


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated profile stats changes")
    return verify_pair(root/"control",root/"trial",base,image)


def main():
    from . import harbor_build
    base=harbor_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-stats-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    player_check.battle(root/"abc",image,field=True)
    result["battle"]=player_check.verify_battle(root/"abc",image,field=True)
    print("PASS",result)


if __name__=="__main__":
    main()
