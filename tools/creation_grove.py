"""English stars, signature weapons and character sheet in the setup book."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess
import struct
import tempfile
from pathlib import Path

from PIL import ImageChops
from . import batch, creation_labels as prompt, creation_profile as profile
from . import creation_vale as vale, latin, name_entry, party_names, regression as r
from . import shop_prompts, status_panel, player_check
from .remaster import check

REPLACEMENTS={}
CODE=0x26E182
OFFSETS=0x26E3E0
TIMING=0x26E3F0
DELAYS=(5,2,16,5,6,3,5,10,8)
STARS=0x3999E8
WEAPONS=0x26E888
LABELS=0x3DDBA0
SIGNS=("Artemis","Athena","Zeus","Ares","Hermes")
ROLES=("Hunters","Scholars","Monarch","Warriors","Traders")
GEAR=("Sword","Greatsword","Axe","Club","Shortsword","Spear","Bow","Martial Skill","None")
HEADINGS=(("Select star of destiny.",10,13),("Name",2,0),("Gender",3,0),("M",1,0),("F",1,0),
          ("yr",1,4),("Title",2,0),("Star",2,0),("Select signature weapon.",10,28))


def edits(image):
    native=r.rom_bytes()
    for start,end in ((0x58A80,0x58AE0),(0x59070,0x595B0),(0x59832,0x598D2),(0x3E963B,0x3E9649)):
        check(image[start:end]==native[start:end],"Changed character setup reader")
    check(image[0x3D1480:0x3D14C0]==native[0x3D1480:0x3D14C0],"Changed Japanese names")
    check(image[0x3E0610:0x3E0790]==native[0x3E0610:0x3E0790],"Changed defaults")
    check(image[vale.DATA:]==b"".join(shop_prompts.cell_data(name,4,0)for name in party_names.NAMES),
          "Changed Vale name masks")
    for pos,data in status_panel.pack(status_panel.titles(image))[:3]:
        check(image[pos:pos+len(data)]==data,"Changed title graphics")
    code=name_entry.assemble("creation_grove")
    masks=shop_prompts.cell_data
    labels=b"".join(masks(*row) for row in HEADINGS)
    stars=b"".join(masks(sign,4,0)+masks(role,3,0) for sign,role in zip(SIGNS,ROLES))
    weapons=b"".join(masks(weapon,4,0) for weapon in GEAR)
    check(len(labels)==1024 and CODE+len(code)<=OFFSETS,"Setup allocation drift")
    chunks=[(CODE,code),(OFFSETS,struct.pack("<5H",*range(0,1120,224))),(TIMING,bytes(DELAYS)),
            (WEAPONS,weapons),(STARS,stars),(LABELS,labels)]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied setup storage")
    # Local calls replace setup-only readers. Short branches skip each
    # superseded pointer calculation and return to native menu management.
    edits={
        0x58AC7:"22 82 E1 E6 80 03",0x59157:"22 00 E2 E6 80 04",
        0x590A5:"4C 02",0x590E5:"03",0x590E9:"38 02",0x5910E:"44 02",0x59118:"48 02",
        0x5912C:"30 02",0x59171:"50 02",0x591A1:"0A",0x591D1:"80 05",
        0x591DD:"22 50 E2 E6 EA",0x59258:"22 B0 E2 E6 80 16",
        0x5939C:"80 02",0x593A8:"22 80 E2 E6 EA",0x593F3:"58 02",
        0x59414:"03",0x59428:"C0",0x5942D:"22 D0 E2 E6 80 23",
        0x59479:"22 20 E3 E6 80 17",0x598BC:"03",
    }
    return [(pos,bytes.fromhex(data))for pos,data in sorted(edits.items())]+chunks


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def capture(folder,image,index,*,poses=False):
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
                   RS_BUSINESS=str(r.TEST/"creation_grove.lua"),
                   RS_ROSTER=str(r.TEST/"creation_vale.lua"),RS_DRIVER=str(r.TEST/script))
        if poses:
            env["RS_SETUP_POSES"]="1"
        if index==10:
            env["RS_BUSINESS"]=str(r.TEST/"creation_grove_cycle.lua")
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
              for i,key in enumerate((*prompt.ROUTES,"wide","cycle"))
              for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()
    profile.seeds(root,base,image)


def compare_page(old,new,shot,actor,title,star,weapon,wide=False,*,cedar=False):
    before,after=[status_panel.screenshot(side,shot)for side in (old,new)]
    diff=ImageChops.difference(before,after)
    black,blue=(8,8,8),(0,0,255)
    def label(left,top,width,text,offset=0,selected=False):
        actual={(x,y,after.getpixel((left+x,top+y)))for x in range(width)for y in range(32)
                if after.getpixel((left+x,top+y)) in (black,blue)}
        expected={(x-1+offset,2*y+dy,blue if selected else black)
                  for x,y in latin.compose(text,batch.FONT)[0]for dy in (0,1)}
        check(actual==expected,f"Changed setup lettering for {text} on {new.name}/{shot}")
        diff.paste((0,0,0),(left,top,left+width,top+32))
    label(112,30,128,title)
    label(160,62,16,"yr",4)
    label(288,46,32,"Name")
    label(288,78,48,"Gender")
    label(288,110,32,"Title")
    label(368,78,16,"F" if actor in (1,2,6,7) else "M")
    label(368,110,128,title)
    if wide and cedar:
        from . import creation_cedar
        for x in range(368,496,16):
            creation_cedar.fixed(after,x,46,"W",True)
    elif wide:
        name_entry.check_letters(new/(shot+".png"),"W"*8,368,46)
    else:
        label(368,46,128,party_names.NAMES[actor])
    if shot.startswith("stars"):
        label(288,318,160,HEADINGS[0][0],13)
        for row,(sign,role) in enumerate(zip(SIGNS,ROLES)):
            label(64,110+32*row,64,sign,selected=row==star)
            label(128,110+32*row,48,role)
    else:
        label(288,142,32,"Star")
        label(368,142,48,SIGNS[star])
        label(288,318,192,HEADINGS[-1][0],28)
        for row,text in enumerate(GEAR):
            label(80,110+32*row,64,text,selected=row==weapon)
    check_pose(before,after,diff,actor,shot)
    check(diff.getbbox() is None,f"Changed outside setup labels on {new.name}/{shot}: {diff.getbbox()}")


def check_pose(before,after,diff,actor,shot):
    """Require both complete portraits to match the same actor's known walk."""
    if shot=="roster":
        # After declining Katarina, the cursor returns to the first roster.
        # These are Khalid's three original frames from Brook, ticks 812–848.
        box=(48,300,88,362)
        poses={"8c6b90211467fc3658174ca6c9f8269d96f7a89cc2557d8dceab3f6b0ebfbba7",
               "43ed0db1beafe758f25b295dfcf72a36972d3f969a5ed48dd917e5e1f7cb5195",
               "1805b998d58493d752513b625d1b49e23cdb6e1695838df0a8168574a1942295"}
    else:
        box=(38,20,92,94)
        poses=json.loads((r.TEST/"creation_grove_poses.json").read_text())[party_names.NAMES[actor]]
    for frame in (before,after):
        check(r.sha(frame.crop(box).tobytes()) in poses,f"Unknown character pose on {shot}")
    diff.paste((0,0,0),box)


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated Grove setup edits")
    titles=status_panel.titles(base)
    for i,key in enumerate((*prompt.ROUTES,"wide")):
        old,new=[root/side/key for side in ("control","trial")]
        wide=key=="wide"
        slot=4 if wide else min(i,7)
        actor=prompt.ACTORS[slot]
        star,weapon=base[0x3E0628+48*actor:0x3E062B+48*actor:2]
        for folder,cart in ((old,base),(new,image)):
            digest=r.sha(cart)
            check((folder/"image.sha256").read_text().strip()==digest,"Wrong setup cartridge")
            if i<8:
                state=json.loads((folder/"snes9x.json").read_text())
                check(state["core"]=="Snes9x" and state["sha256"]==digest and state["frames"]==850 and
                      state["state"]=={"850":{"hero":actor,"seed":profile.SEEDS[i]}},f"Changed {key} seed")
        for shot in ("stars","weapons"):
            record=(new/(shot+".bin")).read_bytes()
            check(record==(old/(shot+".bin")).read_bytes() and record[:2]==bytes([actor,star]),
                  "Changed protagonist or star")
            if shot=="weapons":
                check(record==bytes([actor,star,weapon]),"Changed signature weapon")
            compare_page(old,new,shot,actor,titles[vale.TITLES[slot]],star,weapon,wide)
        if wide:
            vale.verify_custom(old,new)
            continue
        trace=r.read_trace(new)
        check(trace==r.read_trace(old) and trace[0]==(0,"sram","8192") and trace[-1]==(850,"done","850"),
              f"Changed {key} timing")
        decline=key=="decline"
        check([(t,v)for t,k,v in trace if k=="seed"]==([] if decline else [(770,"4F")]),"Changed Mesen seed")
        check([(t,v)for t,k,v in trace if k=="scene"]==([] if decline else [(771,"800"),prompt.SCENES[i]]),
              "Wrong hero route")
        for shot in ("profile","no","roster") if decline else ("profile",):
            record=(new/(shot+".bin")).read_bytes()
            check(record==(old/(shot+".bin")).read_bytes() and len(record)==256,"Changed player samples")
            if shot in ("no","roster"):
                a,b=(status_panel.screenshot(folder,shot) for folder in (old,new))
                diff=ImageChops.difference(a,b)
                check_pose(a,b,diff,actor,shot)
                check(diff.getbbox() is None,f"Changed {shot} outside walking sprite")
            else:
                check((new/(shot+".png")).read_bytes()==(old/(shot+".png")).read_bytes(),f"Changed {shot} screen")
        record=(new/"profile.bin").read_bytes()
        check(record[0]==actor and record[136:138]==bytes([star,weapon]),"Wrong character defaults")
        check((new/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed confirmation graphics")
    cycle=verify_cycle(root/"control/cycle",root/"trial/cycle",base,image)
    return dict(heroes=8,pages=20,seeds=8,stars=len(SIGNS),weapons=len(GEAR),cycle=cycle,
                decline=True,custom="WWWWWWWW")


def verify_cycle(old,new,base,image,*,profile_check=None):
    for folder,cart in ((old,base),(new,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Wrong cycling cartridge")
    trace=r.read_trace(new)
    check(trace==r.read_trace(old) and trace[-1]==(1315,"done","1315"),"Changed input loop")
    rows={key:tuple(map(int,value.split()))for _,key,value in trace}
    checks=[(f"stars{i}",i%5,None)for i in range(7)]
    checks.extend((f"weapons{i}",1,i%9)for i in range(10))
    checks.extend((("starsBack",0,None),("weaponsBack",0,0),("weaponsNone",0,8),("weaponsFinal",0,7)))
    title=status_panel.titles(base)[0]
    for key,star,weapon in checks:
        check(rows[key][0]==star and (weapon is None or rows[key][1:3]==(weapon,star)),
              f"Wrong choice on {key}")
        compare_page(old,new,key,0,title,star,weapon)
    check(rows["profile"]==(0,7,0,7),"Missing Martial Skill selection")
    if profile_check:
        profile_check(old,new,"profile",0)
    else:
        check((new/"profile.png").read_bytes()==(old/"profile.png").read_bytes(),"Changed custom profile")
    return len(checks)


def check_poses(root,base):
    """Reproduce all 24 trusted walks from a control without Grove setup edits."""
    expected=json.loads((r.TEST/"creation_grove_poses.json").read_text())
    for i,key in enumerate(prompt.ROUTES[:8]):
        folder=root/key
        capture(folder,base,i,poses=True)
        samples={r.sha(status_panel.screenshot(folder,f"step{t}").crop((38,20,92,94)).tobytes())
                 for t in range(645,691,3)}
        check(len(samples)==3 and sorted(samples)==expected[key],f"Changed {key} animation")


def main():
    from . import brook_build
    base=brook_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-grove-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    player_check.battle(root/"abc",image,field=True)
    result["battle"]=player_check.verify_battle(root/"abc",image,field=True)
    print("PASS",result)


if __name__=="__main__":
    main()
