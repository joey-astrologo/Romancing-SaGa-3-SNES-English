"""Display the complete default name on the keyboard until the first deletion."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import struct
import tempfile

from PIL import ImageChops
from . import batch, creation_labels as prompt, creation_profile as profile, latin, party_names, status_panel
from . import creation_grove as grove, creation_vale as vale, name_entry, regression as r, shop_prompts
from .remaster import check

ATLAS=0x69A00
REPLACEMENTS={ATLAS:"7eaa7fad836a4d2b239d874fd44c960cd9b356d012de04ce11e9a07fa685633a"}
SLOT=0x58B87
ERASE=0x58ED3
CODE=0x26ED08


def atlas():
    # Both edge columns are duplicates in the double-width masks.
    # Leave one clear column on each side of the two widest capitals.
    indices,wide=name_entry.table(2)
    data=bytearray(wide)
    for ch in "MW":
        pos=struct.unpack_from("<H",indices,name_entry.CODES[ch]*2)[0]-0x9A00
        for y in range(16):
            i=pos+128*(y//8)+y%8
            check((data[i]>>6) in (0,3) and (data[i+8]&3) in (0,3),"Unexpected glyph edge")
            data[i]&=0x7F
            data[i+8]&=0xFE
    return bytes(data)


def edits(image):
    native=r.rom_bytes()
    check(image[0x58B32:0x58BDE]==native[0x58B32:0x58BDE] and
          image[0x58EC7:0x58F24]==native[0x58EC7:0x58F24],"Changed keyboard initialization or erase")
    check(r.sha(image[ATLAS:ATLAS+2048])==REPLACEMENTS[ATLAS],"Changed high-resolution glyphs")
    check(image[0x52B00:0x52D00]==name_entry.table(2)[0],"Changed keyboard pointers")
    check(image[0x58AC7:0x58ACD]==bytes.fromhex("22 82 E1 E6 80 03"),"Missing Grove title call")
    upload=name_entry.assemble("creation_grove")[:0x7E]
    check(image[grove.CODE:grove.CODE+len(upload)]==upload,"Changed Grove name upload")
    check(image[0x58E2E:0x58E31]==bytes.fromhex("20 80 29") and
          image[0x52980:0x52993]==name_entry.assemble("player_names")[0x30:],"Changed insertion guard")
    check(image[0x3D1480:0x3D14C0]==native[0x3D1480:0x3D14C0],"Changed Japanese names")
    for actor,text in enumerate(party_names.NAMES):
        row=vale.DATA+128*actor
        jp=image[0x3D1480+8*actor:0x3D1488+8*actor]
        count=len(jp.rstrip(b"\x50"))
        check(1<=count<=4 and 0x50 not in jp[:count],"Unexpected keyboard length")
        check(image[row:row+128]==shop_prompts.cell_data(text,count,0).ljust(128,b"\0"),
              f"Changed default mask or keyboard overflow for {text}")
    code=name_entry.assemble("creation_cedar")
    check(len(code)<=248 and image[CODE:CODE+len(code)]==b"\xff"*len(code),"Occupied keyboard storage")
    return [(SLOT,b"\xce"),(ERASE,bytes.fromhex("22 08 ed e6 ea")),(ATLAS,atlas()),(CODE,code)]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def capture(folder,image,index,*,driver=None):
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
                   RS_BUSINESS=str(r.TEST/"creation_cedar.lua"),RS_GROVE=str(r.TEST/"creation_grove.lua"),
                   RS_ROSTER=str(r.TEST/"creation_vale.lua"),RS_DRIVER=str(r.TEST/script))
        if index==10:
            env["RS_BUSINESS"]=str(r.TEST/"creation_grove_cycle.lua")
        if index==11:
            env["RS_BUSINESS"]=str(r.TEST/"creation_cedar_edit.lua")
        if driver in ("sycamore_digits.lua","item_potions.lua","item_wide_potions.lua","item_attack.lua"):
            from . import fennel_input
            if fennel_input.installed(image):
                env["RS_BEDROOM"]=str(r.TEST/"fennel_input.lua")
        if driver:
            env["RS_BUSINESS"]=str(r.TEST/driver)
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
              for i,key in enumerate((*prompt.ROUTES,"wide","cycle","edit"))
              for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()
    profile.seeds(root,base,image)
    save_trial(root/"control",base)
    save_trial(root/"trial",image)


def save_trial(root,image):
    import sys
    core = r.CORES/"snes9x_libretro.dylib"
    data = r.fills()["FF"]
    for route in ("save","load"):
        destination = root/route
        destination.mkdir()
        (destination/"initial.srm").write_bytes(data)
        with tempfile.TemporaryDirectory(dir=destination) as private:
            path=Path(private)
            (path/"test.sfc").write_bytes(image)
            (path/"initial.srm").write_bytes(data)
            subprocess.run([sys.executable,r.ROOT/"tools/creation_cedar_save.py",core,route],
                           cwd=path,env=dict(os.environ,HOME=private),check=True,timeout=180)
            for file in path.iterdir():
                if file.suffix in (".json",".png") or file.name=="final.srm":
                    file.replace(destination/file.name)
        data=(destination/"final.srm").read_bytes()


def fixed(screen,left,top,char,cedar,scale=2):
    """Independently compare one high-resolution cell against Bold."""
    points,width=latin.letter(char,batch.FONT)
    expected={(9-width+2*x+dx,scale*y+dy) for x,y in points for dx in range(2) for dy in range(scale)}
    if cedar and char in "MW":
        expected={p for p in expected if 0<p[0]<15}
    colors={(8,8,8),(0,0,255)} if scale==2 else {(8,8,8)}
    actual={(x,y) for y in range(16*scale)for x in range(16)
            if screen.getpixel((left+x,top+y)) in colors}
    if left==352 and any(screen.getpixel((left+x,top+y))==(0,0,255) for x,y in actual):
        # At the highlighted key the pointer covers two columns of the
        # glyph on two scanlines. Match the pointer itself on both sides.
        for x in range(2):
            for y in (16,17,20,21):
                check(screen.getpixel((left+x,top+y))==(49,49,49),"Changed keyboard cursor")
                expected.discard((x,y))
    check(actual==expected,f"Changed {char} at {left},{top}")


def field(before,after,diff,left,top,text,scale=2):
    for i,c in enumerate(text):
        x=left+16*i
        fixed(before,x,top,c,False,scale)
        fixed(after,x,top,c,True,scale)
        if c in "MW":
            # Only the two formerly duplicated outer columns can differ.
            for col in (x,x+15):
                diff.paste((0,0,0),(col,top,col+1,top+16*scale))


def screen_pair(old,new,shot,actor,*,grid=False,default=False,custom="",position=(112,46)):
    a,b=[status_panel.screenshot(side,str(shot))for side in (old,new)]
    diff=ImageChops.difference(a,b)
    if grid:
        field(a,b,diff,352,142,"M")
        field(a,b,diff,352,206,"W")
    if default:
        text=party_names.NAMES[actor]
        count=len(r.rom_bytes()[0x3D1480+8*actor:0x3D1488+8*actor].rstrip(b"\x50"))
        vale.lettering(b,112,46,16*count,text)
        diff.paste((0,0,0),(112,46,112+16*count,78))
    if custom:
        field(a,b,diff,*position,custom)
    grove.check_pose(a,b,diff,actor,str(shot))
    check(diff.getbbox() is None,f"Changed outside keyboard fields on {new.name}/{shot}: {diff.getbbox()}")


def verify_edit(old,new,base,screen=screen_pair):
    trace=r.read_trace(new)
    check(trace==r.read_trace(old) and trace[-1]==(1100,"done","1100"),"Changed edit controls")
    states={f:bytes.fromhex(v.split()[-1]) for f,k,v in trace if k=="edit"}
    original=base[0x3D1480:0x3D1488]
    for t,n in ((560,4),(590,4),(620,4),(650,3),(680,3),(710,2),(740,1),(770,0)):
        check(states[t]==original[:n].ljust(8,b"\x50"),f"Unexpected Julian mask on {t}")
        screen(old,new,t,0,grid=True,default=n==4)
    for t in (920,950,980,1010,1040,1070,1100):
        name="MM" if t==950 else "M"
        check(states[t]==name_entry.encode(name.ljust(8)),"Changed edited Julian name")
        position=(112,46) if t<=980 else (112,30) if t==1100 else (368,46)
        screen(old,new,t,0,grid=t<=980,custom=name+("M" if t<=980 else ""),position=position)


def verify_wide(old,new,screen=screen_pair):
    trace=r.read_trace(new)
    check(trace==r.read_trace(old) and trace[-1]==(2640,"done","2640"),"Changed Sarah controls")
    states={f:bytes.fromhex(v.split()[-1]) for f,k,v in trace if k=="state"}
    for t,n in ((590,2),(620,1),(650,0)):
        check(states[t]==b"\x8c\xa8"[:n].ljust(8,b"\x50"),"Wrong Sarah erase state")
        screen(old,new,t,2,grid=True,default=n==2)
    text="W"*8
    for t in (1070,1100,1250,1280,1340,1370):
        check(states[t]==name_entry.encode(text),"Eight W limit changed")
        position=(112,46) if t<=1250 else (112,30) if t==1370 else (368,46)
        screen(old,new,t,2,grid=t<=1250,custom=text,position=position)
    name_entry.check_row(new/"2330.png",text,16,135)
    name_entry.check_row(new/"2330.png","cute as a puppy!",16,151)
    from PIL import Image
    def dialogue(folder,tick):
        with Image.open(folder/f"{tick}.png")as frame:
            return frame.convert("RGB")
    diff=ImageChops.difference(dialogue(old,2330),dialogue(new,2330))
    box=(152,170,160,175)
    check(any(dialogue(old,t).crop(box).tobytes()==dialogue(new,2330).crop(box).tobytes()
              for t in (2310,2330,2340)),"Changed advance arrow")
    diff.paste((0,0,0),box)
    check(diff.getbbox() is None,"Changed custom dialogue pixels")


def verify_save(root,compare=field):
    from PIL import Image
    old,new=root/"control",root/"trial"
    for route in ("save","load"):
        a,b=[json.loads((side/route/"core.json").read_text())for side in (old,new)]
        check(a==b and b["route"]==route and b["core"]=="Snes9x","Changed MM save route")
        expected={9415,9850} if route=="save" else {680,1450,1670,1755}
        check(set(map(int,b["state"]))==expected,"Wrong MM samples")
        check(all(state["name"]==name_entry.encode("MM      ").hex() and state["hero"]==7
                  for state in b["state"].values()),"MM lost on restart")
    save=(new/"save/final.srm").read_bytes()
    check(len(save)==8192 and save!=r.fills()["FF"] and save==(old/"save/final.srm").read_bytes()
          ==(new/"load/initial.srm").read_bytes()==(new/"load/final.srm").read_bytes(),"MM slot changed")
    for key,positions in (("save/menu",[(112,23)]),("save/slots",[(96,39)]),
                          ("save/saved",[(96,39),(96,87)]),("load/load",[(96,87)])):
        a,b=[Image.open(side/(key+".png")).convert("RGB")for side in (old,new)]
        check(a.size==b.size==(512,224),"Unexpected menu size")
        diff=ImageChops.difference(a,b)
        for pos in positions:
            compare(a,b,diff,*pos,"MM",scale=1)
        check(diff.getbbox() is None,"Changed unrelated MM menu pixels")


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated Cedar edits")
    return verify_routes(root,base,image)


def verify_routes(root,base,image,*,screen=screen_pair,compare=field):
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
        original=base[0x3D1480+8*actor:0x3D1488+8*actor]
        expected=bytes((actor,len(original.rstrip(b"\x50"))))+original
        check((old/"keyboard.bin").read_bytes()==expected==(new/"keyboard.bin").read_bytes(),
              "Changed original keyboard record")
        screen(old,new,"keyboard",actor,grid=True,default=True)
        for shot in ("stars","weapons"):
            record=(new/(shot+".bin")).read_bytes()
            check(record==(old/(shot+".bin")).read_bytes() and record[:2]==bytes([actor,star]),
                  "Changed protagonist or star")
            if shot=="weapons":
                check(record==bytes([actor,star,weapon]),"Changed signature weapon")
            # The translated setup itself remains subject to Grove's full
            # page checks. For W compare its original mask first, then require
            # identical pixels apart from the adjusted outer columns.
            grove.compare_page(old,old if wide else new,shot,actor,titles[vale.TITLES[slot]],star,weapon,wide,
                               cedar=screen is not screen_pair)
            if wide:
                screen(old,new,shot,actor,custom="W"*8,position=(368,46))
        if wide:
            verify_wide(old,new,screen)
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
            if screen is not screen_pair:
                screen(old,new,shot,actor)
            elif shot in ("no","roster"):
                a,b=(status_panel.screenshot(folder,shot) for folder in (old,new))
                diff=ImageChops.difference(a,b)
                grove.check_pose(a,b,diff,actor,shot)
                check(diff.getbbox() is None,f"Changed {shot} outside walking sprite")
            elif shot=="profile" and actor in (5,6):
                screen(old,new,shot,actor,custom=party_names.NAMES[actor],position=(112,30))
            else:
                screen(old,new,shot,actor)
        record=(new/"profile.bin").read_bytes()
        check(record[0]==actor and record[136:138]==bytes([star,weapon]),"Wrong character defaults")
        check((new/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed confirmation graphics")
    for side,cart in (("control",base),("trial",image)):
        check((root/side/"edit/image.sha256").read_text().strip()==r.sha(cart),"Wrong edit cartridge")
    verify_edit(root/"control/edit",root/"trial/edit",base,screen)
    verify_save(root,compare)
    cycle=grove.verify_cycle(root/"control/cycle",root/"trial/cycle",base,image,profile_check=None if screen is screen_pair else screen)
    return dict(heroes=8,pages=20,seeds=8,stars=len(grove.SIGNS),weapons=len(grove.GEAR),cycle=cycle,
                decline=True,custom="WWWWWWWW",defaults=8,edits=15,menu_fields=5)


def main():
    from . import grove_build, player_check
    base=grove_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-cedar-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    player_check.battle(root/"abc",image,field=True)
    result["battle"]=player_check.verify_battle(root/"abc",image,field=True,english_headers=True)
    print("PASS",result)


if __name__=="__main__":
    main()
