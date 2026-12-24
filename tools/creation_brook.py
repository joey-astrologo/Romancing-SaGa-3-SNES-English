"""Opening page headings, gender choices, age suffix and instructions."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import ImageChops
from . import batch, creation_labels as prompt, creation_profile as profile, creation_vale as vale
from . import latin, name_entry, player_check, regression as r, shop_prompts, status_panel
from .remaster import check

REPLACEMENTS={}
CODE=0x3FF380
TIMING=0x3FF3FC
DATA=0x3FF400
DELAYS=(8,16)
# Text, cells and horizontal inset. The first seven cells stay resident.
LABELS=(("Male",3,4),("Female",3,0),("Gender",3,0),("yr",1,4),
        ("Select a gender.",7,14),("Select a character.",7,6))


def graphics():
    male,female,gender,age,first,second=[shop_prompts.cell_data(*item) for item in LABELS]
    # The second transfer replaces the last ten cells, including two from Gender.
    common=gender[32:]+age
    return male+female+gender[:32]+common+first+common+second


def edits(image):
    native=r.rom_bytes()
    for pos,end in ((0x5880F,0x589E0),(0x59BFE,0x59C8E),(0x3DFAB7,0x3DFAED)):
        check(image[pos:end]==native[pos:end],"Changed opening selection source")
    code=name_entry.assemble("creation_brook")
    check(CODE+len(code)<=TIMING and code[0:2]==code[16:18]==code[32:34]==b"\xda\x5a","Selection code drift")
    chunks=[(CODE,code),(TIMING,struct.pack("<2H",*DELAYS)),(DATA,graphics())]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied selection storage")
    # The native map advances by four tiles per 16-pixel cell.
    edits={
        0x58831:"22 80 F3 FF EA",0x588BB:"22 90 F3 FF EA",0x589A3:"22 A0 F3 FF EA",
        0x58837:"07",0x58844:"03", # Initial heading
        0x5885D:"03",0x58861:"BE 01", # Gender
        0x58885:"03",0x58889:"A6 01",0x58899:"03",0x5889D:"B2 01", # Options
        0x588C1:"13",0x588CE:"07",0x588D2:"CE 01", # Instruction
        0x589B6:"03",0x589D4:"03",0x589D8:"B2 01", # Collapse choices
        0x59C02:"07",0x59C0F:"03",0x59C18:"A6 01",0x59C22:"B2 01", # Page change
        0x59C87:"CA 01", # Age
    }
    return [(pos,bytes.fromhex(data)) for pos,data in sorted(edits.items())]+chunks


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
                   RS_BUSINESS=str(r.TEST/"creation_brook.lua"),
                   RS_ROSTER=str(r.TEST/"creation_vale.lua"),RS_DRIVER=str(r.TEST/script))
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


def compare_page(old,new,shot,female):
    before,after=[status_panel.screenshot(side,shot) for side in (old,new)]
    diff=ImageChops.difference(before,after)
    chosen=shot=="selection"
    # Verify all ink including the margins freed by the shorter headings.
    def label(left,top,width,index,inset=0):
        observed={(x,y)for x in range(width)for y in range(32)
                  if after.getpixel((left+x,top+y))==(8,8,8)}
        expected=set()
        if index is not None:
            text,_,offset=LABELS[index]
            expected={(x-1+offset+inset,2*y+dy)for x,y in latin.compose(text,batch.FONT)[0]
                      for dy in (0,1)}
        check(observed==expected,f"Selection ink changed at {left},{top} on {shot}")
        diff.paste((0,0,0),(left,top,left+width,top+32))
    label(64,46,128,int(female),48)
    label(288,78,48,2)
    label(384,78,48,int(female and chosen))
    label(384,110,48,None if chosen else 1)
    label(288,318,160,5 if chosen else 4,16)
    for row in range(4):
        label(224,110+row*64,16,3)
    if shot in ("choice","roster") and not female:
        # The fourth walk cycle can land one pose away before pressing A.
        # The decline control samples a full walk cycle on this page.
        box=(48,300,88,362)
        check(any(status_panel.screenshot(old.parent/"decline",f"walk{t}").crop(box).tobytes()==
                  after.crop(box).tobytes() for t in range(812,849,4)),"Changed Khalid pose")
        diff.paste((0,0,0),box)
    check(diff.getbbox() is None,f"Changed outside selection labels on {shot}: {diff.getbbox()}")


def verify(root,base,image):
    check(apply(base)==image,"Expected only Brook opening label changes")
    titles=status_panel.titles(base)
    transfers=0
    pages=0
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
        vale.rows(new,count,titles)
        transfers+=count
        for shot in ("opening","choice","selection"):
            compare_page(old,new,shot,i>=4 and shot!="opening")
            pages+=1
        if key=="wide":
            vale.verify_custom(old,new)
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
            check((new/"no.png").read_bytes()==(old/"no.png").read_bytes(),"Changed No screen")
            compare_page(old,new,"roster",False)
            pages+=1
    return dict(heroes=8,labels=len(LABELS),decline=True,custom="WWWWWWWW",pages=pages,seeds=8,rows=transfers)


def main():
    from . import vale_build
    base=vale_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-brook-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    player_check.battle(root/"abc",image,field=True)
    result["battle"]=player_check.verify_battle(root/"abc",image,field=True)
    print("PASS",result)


if __name__=="__main__":
    main()
