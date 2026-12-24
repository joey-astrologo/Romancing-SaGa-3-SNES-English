"""Repeat isolated formation and drop cases from two pre-award Birch states."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile

from . import aspen_hp, batch, brook_storage, latin, post_combat, regression as r
from .remaster import check

FORMATIONS={"10":"Desert Lance","1":"Wedge","2":"Whirlwind","3":"Rising Phoenix","4":"Genbu Stance"}
DROPS=("base","hp","fish","last","full","packed","near","stack")
FIXTURE=r.TEST/"aspen_checkpoint.lua"


def run(folder,image,script,**params):
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        env={key:v for key,v in os.environ.items() if not key.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),**params)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=240",path,r.TEST/script],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=270,check=True)
        check(path.read_bytes()==image,"Changed replay image")
    (folder/"image.sha256").write_text(r.sha(image))


def checkpoints(root,parent):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Wrong opening state")
    def forest():
        folder=root/"forest"
        folder.mkdir()
        (folder/"initial.srm").write_bytes(r.fills()["FF"])
        run(folder,parent[1],FIXTURE,RS_POWER=str(r.POWER),RS_OPENING=str(r.TEST/"opening.lua"),
            RS_BATTLE="1",RS_SYNC_OPENING="1",RS_ABILITY="1",RS_LAST="9802")
    with ThreadPoolExecutor(2) as pool:
        job=pool.submit(forest)
        post_combat.replay(root,parent,"6E6","menus",wrapper=FIXTURE)
        job.result()


def capture(root,parent,trial):
    root=root.resolve()
    root.mkdir()
    check(r.sha(parent[1])==brook_storage.BIRCH,"Expected Birch states")
    checkpoints(root,parent)
    (root/"source.sha256").write_text(r.sha(parent[1]))
    with ThreadPoolExecutor(3) as pool:
        jobs=[]
        for case in (*FORMATIONS,*DROPS):
            state=root/("forest" if case in FORMATIONS else "menus6E6")/"start.mss"
            for side,cart in (("control",parent),("trial",trial)):
                jobs.append(pool.submit(run,root/side/case,cart[1],"aspen_cases.lua",
                                        RS_CASE=case,RS_STATE=str(state)))
        for job in jobs:
            job.result()


def verify_hp(control,trial):
    from PIL import Image, ImageChops
    data=bytearray((control/"bubble.bin").read_bytes())
    check(len(data)==1024,"Truncated HP buffer")
    for start,strip in zip((16,528),aspen_hp.strips()):
        data[start:start+208]=strip
    check(data==(trial/"bubble.bin").read_bytes(),"Changed HP staging")
    # Compare the real transfers, including the first half of the closing
    # window. Two preceding captures keep Mesen's display thread current.
    for tick in range(11190,11195):
        old,new=((p/f"{tick}-vram.bin").read_bytes() for p in (control,trial))
        oam,other=((p/f"{tick}-oam.bin").read_bytes() for p in (control,trial))
        check(len(old)==65536 and oam==other and len(oam)==544,"Changed HP sprites")
        start=0x5ad0
        skip=512 if tick==11194 else 0
        check(old[start+skip:start+1024]==(control/"bubble.bin").read_bytes()[skip:],
              "Wrong HP control transfer")
        check(new==old[:start+skip]+data[skip:]+old[start+1024:],"Changed HP video memory")
        if skip:
            check(new[0x5ae0:0x5bb0]==bytes(208),"Uncleared HP tiles")
    before,after=(Image.open(path/"11192.png").convert("RGB") for path in (control,trial))
    check(before.size==after.size==(256,224),"Wrong HP frame size")
    ink,width=latin.compose(aspen_hp.LABEL,batch.FONT)
    expected={(x+112+(104-width)//2,y+103) for x,y in ink}
    for x in range(112,216):
        for y in range(103,119):
            color=(24,)*3 if (x,y) in expected else (123,107,90)
            check(after.getpixel((x,y))==color,"Wrong HP lettering")
    diff=ImageChops.difference(before,after)
    check(diff.getbbox() is not None,"Missing HP replacement")
    diff.paste(0,(112,103,216,119))
    check(diff.getbbox() is None,"Changed scenery around HP")
    return len(ink)


def inventory(case,before,after,rows):
    check(len(before)==len(after)==0x46a,"Truncated party capture")
    expected=bytearray(before)
    if case in ("packed","full","last"):
        slots=31 if case=="last" else 32
        check(before[0x32b:0x32a+2*slots:2]==bytes([1])*slots and
              before[0x369]==int(slots==32) and (before[0x32a]==0xdc)==(case=="packed"),
              "Wrong occupied slots")
    if case in ("near","stack"):
        check(before[0x32a:0x32c]==bytes([0xdc,98 if case=="near" else 99]),"Wrong stack setup")
    skip=case in ("packed","full","stack")
    item=0xdb if case=="fish" else 0xdc
    if not skip:
        offset={"near":0x32a,"last":0x368}.get(case,0x32e)
        check(before[offset+1]==(98 if case=="near" else 0),"Wrong target slot")
        expected[offset:offset+2]=bytes([item,before[offset+1]+1])
    check(expected[0x32a:]==after[0x32a:],"Wrong item award or storage change")
    start=11198 if case=="hp" else 11199
    calls=[(int(v[0]),v[1],int(v[5],16)) for v in rows if v[1] in ("C2CEE6","C2CEEA")]
    check(calls==([] if skip else [(start,"C2CEE6",item),(start+1,"C2CEEA",item)]),
          "Changed item announcement")
    attempts=sum(v[1]=="C2E0BC" for v in rows)
    check(attempts=={"full":0,"packed":0,"stack":4}.get(case,1),"Wrong drop attempts")
    check([v[5] for v in rows if v[1]=="C2E0BE"]==(["DB"] if case=="fish" else []),
          "Wrong drop override")
    hp=case=="hp"
    check(before[20:24]==(b"\xe0\x03" if hp else b"\xe7\x03")*2 and
          after[20:24]==(b"\xe1\x03" if hp else b"\xe7\x03")*2,"Wrong HP update")
    check([(v[0],v[1],v[2],v[3],v[4],v[8],v[9]) for v in rows if v[1] in ("C2CD9E","C2CDA2")]==
          ([(frame,pc,"FD9A5E","0D15","0008","03E0","03E1")
            for frame,pc in (("11184","C2CD9E"),("11185","C2CDA2"))] if hp else []),"Wrong HP draw")
    return dict(attempts=attempts,award=None if skip else item)


def verify(root,parent,trial):
    from . import field_menu
    names=field_menu.formations(trial[1])
    check((root/"source.sha256").read_text()==r.sha(parent[1])==brook_storage.BIRCH,"Wrong case source")
    sprites=set()
    result=dict(drops={},formations={})
    for case in (*FORMATIONS,*DROPS):
        a,b=(root/side/case for side in ("control","trial"))
        for path,cart in ((a,parent),(b,trial)):
            check((path/"image.sha256").read_text()==r.sha(cart[1]),"Wrong case image")
        def same(name):
            data=(a/name).read_bytes()
            check(data==(b/name).read_bytes(),f"Changed {case} {name}")
            return data
        rows=[line.split() for line in same("cases.tsv").decode().splitlines()]
        before,after=(same(name+".bin") for name in ("before","after"))
        if case in FORMATIONS:
            check(rows[1]==["formation","10",case] and names[int(case)]==FORMATIONS[case]
                  and before[0x322]==after[0x322]==int(case),"Wrong formation")
            calls=[(v[0],v[2]) for v in rows if v[1]=="C2CC78"]
            last=("11324","FD2860") if case in ("2","4") else ("11323","FD2CD4")
            check(calls==[("10959","FD34CC"),("11096","FD3260"),last]
                  and rows[-1][:2]==["11420","000001"],"Changed forest actions")
            for tick in (10560,10680,10980,11340):
                check(len(same(f"{tick}-vram.bin"))==65536 and len(same(f"{tick}-oam.bin"))==544,
                      "Incomplete formation graphics")
            sprites.add(r.sha(same("10680-oam.bin")))
            result["formations"][names[int(case)]]=len(calls)
        else:
            check(rows[0][:2]==["11000","000000"] and rows[-1][:2]==["11250","000001"],
                  "Incomplete victory case")
            result["drops"][case]=inventory(case,before,after,rows)
            if case=="hp":
                result["hp_pixels"]=verify_hp(a,b)
            if case not in ("full","packed","stack"):
                same("11212.png")
    check(len(sprites)==len(FORMATIONS),"Missing distinct party layouts")
    return result
