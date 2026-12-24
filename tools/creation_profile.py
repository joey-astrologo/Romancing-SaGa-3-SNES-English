"""Render default hero names in English on the final confirmation profile."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops
from . import creation_labels as prompt, name_entry, party_names, regression as r, status_panel
from .remaster import check

CALL=0x595D4
ACTOR=0x52A2A
ENTRY=0x52950
REPLACEMENTS={ENTRY:"ec7e162b73092ad1c7f59e46aba2b9fc50bedaaea04a6d694517b8278fe145c0"}


def edits(image):
    check(image[CALL-4:CALL+7]==bytes.fromhex("A9 08 85 06 20 50 29 A9 E0 8D 01"),
          "Changed profile call")
    code=name_entry.assemble("party_names")
    check(image[party_names.CODE:party_names.CODE+len(code)]==code,"Changed party name reader")
    check(image[party_names.TABLE:party_names.TABLE+64]==b"".join(
          name_entry.encode(name.ljust(8)) for name in party_names.NAMES),"Changed English labels")
    check(image[0x3D1480:0x3D14C0]==r.rom_bytes()[0x3D1480:0x3D14C0],"Changed original names")
    old=name_entry.assemble("player_names")
    check(r.sha(old)==REPLACEMENTS[ENTRY] and image[ENTRY:ENTRY+len(old)]==old,"Wrong profile reader")
    code=name_entry.assemble("creation_profile")
    check(len(code)==43,"Changed profile size")
    # Enter the existing party name comparison at C5:2A30 in A16.
    actor=bytes.fromhex("AD 00 F0 29 FF 00")
    check(image[ACTOR:ACTOR+len(actor)]==b"\xff"*len(actor),"Occupied actor lookup")
    return [(ENTRY,code+old[len(code):]),(ACTOR,actor)]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def custom(folder,cart):
    folder.mkdir()
    name_entry.capture(folder,cart,"wide")
    (folder/"image.sha256").write_text(r.sha(cart)+"\n")


def custom_pair(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(custom,(root/"control/wide",root/"trial/wide"),(base,image)))


def replay(root,base,image):
    prompt.replay(root,base,image)
    custom_pair(root,base,image)
    seeds(root,base,image)


# The latch at C0:01AA samples the horizontal counter; the resulting byte
# at WRAM $0A controls later encounter timing. Sample after the event opens.
SEEDS=(0xB0,0xB6,0xB3,0xB5,0xB0,0xB8,0xB1,0xB2)


def seed_worker(route,library):
    from . import core_boot as core
    from unittest.mock import patch
    standard=core.button

    def select(frame,_):
        if 300<=frame<304 and route>=4:
            return core.DOWN
        if 375<=frame<375+(route%4)*30 and (frame-375)%30<4:
            return core.DOWN
        return standard(frame,"field-julian")

    def sample(ptr):
        return {"seed":ctypes.string_at(ptr+0x0A,1)[0],"hero":ctypes.string_at(ptr+0xF000,1)[0]}

    with patch.dict(core.NATURAL,{"creation":{850:"opening"}}),patch.object(core,"button",select), \
         patch.object(core,"opening_state",sample):
        core.run(library,Path.cwd()/"test.sfc",r.fills()["FF"],"creation")


def seed(folder,cart,route):
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)
        (path/"test.sfc").write_bytes(cart)
        # Isolate emulator files while retaining the installed Pillow module.
        libraries=os.pathsep.join((str(r.ROOT),str(Path(ImageChops.__file__).parents[1])))
        with (folder/"snes9x.log").open("w") as out:
            subprocess.run([sys.executable,"-B","-m","tools.creation_profile","--seed-worker",str(route),
                            r.CORES/"snes9x_libretro.dylib"],cwd=tmp,env=dict(os.environ,HOME=tmp,
                            PYTHONPATH=libraries),stdout=out,stderr=subprocess.STDOUT,timeout=75,check=True)
        check((path/"test.sfc").read_bytes()==cart,"Changed Snes9x cartridge")
        result=json.loads((path/"core.json").read_text())
        result["sha256"]=r.sha(cart)
        (folder/"snes9x.json").write_text(json.dumps(result,indent=2)+"\n")


def seeds(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        tasks=[pool.submit(seed,root/side/key,cart,i)
               for i,key in enumerate(prompt.ROUTES[:-1]) for side,cart in (("control",base),("trial",image))]
        for task in tasks:
            task.result()


def verify_custom(root,base,image):
    old,new=root/"control/wide",root/"trial/wide"
    check(r.read_trace(old)==r.read_trace(new),"Changed custom name timeline")
    text="W"*8
    for folder,cart in ((old,base),(new,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Changed wide-name cartridge")
        rows=r.read_trace(folder)
        check(rows[0]==(0,"sram","8192") and rows[-1]==(2640,"done","2640"),"Incomplete custom route")
        check([v for _,k,v in rows if k=="scene"]==["800","846","848"],"Changed Sarah route")
        states={t:bytes.fromhex(v.split()[-1]) for t,k,v in rows if k=="state"}
        check(states[560]==cart[0x3D1490:0x3D1498] and states[650]==b"P"*8 and
              states[1370]==states[2330]==name_entry.encode(text),"Changed player name")
        name_entry.check_letters(folder/"1370.png",text,112,30)
        name_entry.check_row(folder/"2330.png",text,16,135)
    # The keyboard path retains Relay timing, including the animated
    # portrait and advance arrow at the two sampled frames.
    for tick in (1370,2330):
        check((old/f"{tick}.png").read_bytes()==(new/f"{tick}.png").read_bytes(),
              f"Changed custom-name capture at {tick}")


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated profile name changes")
    verify_custom(root,base,image)
    count=0
    for i,key in enumerate(prompt.ROUTES):
        old,new=root/"control"/key,root/"trial"/key
        actor=prompt.ACTORS[i]
        name=party_names.NAMES[actor]
        decline=key=="decline"
        rows=r.read_trace(new)
        check(rows==r.read_trace(old) and rows[0]==(0,"sram","8192") and rows[-1]==(850,"done","850"),
              f"Changed {key} profile timing")
        check([(t,v) for t,k,v in rows if k=="seed"]==([] if decline else [(770,"4F")]),
              "Changed Mesen counter")
        check([(t,v) for t,k,v in rows if k=="scene"]==([] if decline else [(771,"800"),prompt.SCENES[i]]),
              "Unexpected hero route")
        shots=[(745,"profile")]+([(765,"no"),(840,"roster")] if decline else [])
        check([(t,v) for t,k,v in rows if k=="screen"]==shots,"Missing profile screenshots")
        for folder,cart in ((old,base),(new,image)):
            digest=r.sha(cart)
            check((folder/"image.sha256").read_text().strip()==digest,"Wrong profile cartridge")
            check((folder/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed prompt graphics")
            if not decline:
                state=json.loads((folder/"snes9x.json").read_text())
                check(state["core"]=="Snes9x" and state["sha256"]==digest and state["frames"]==850 and
                      state["state"]=={"850":{"hero":actor,"seed":SEEDS[i]}},f"Changed {key} seed")
        for _,shot in shots:
            record=(new/(shot+".bin")).read_bytes()
            check(record==(old/(shot+".bin")).read_bytes() and len(record)==256,"Changed actor bytes")
            diff=ImageChops.difference(*(status_panel.screenshot(folder,shot) for folder in (old,new)))
            if shot!="roster":
                origin=0x3D1480+8*actor
                check(record[0]==actor and record[128:136]==image[origin:origin+8],"Changed default name")
                name_entry.check_letters(new/(shot+".png"),name.ljust(8),112,30)
                diff.paste((0,0,0),(112,30,240,62))
            check(diff.getbbox() is None,f"Pixels changed beyond the {key} name on {shot}")
            count+=1
    return dict(heroes=8,decline=True,custom="WWWWWWWW",screens=count+2,seeds=8)


def main():
    from . import relay_build
    base=relay_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-profile-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    print("PASS",result)


if __name__=="__main__":
    if sys.argv[1:2]==["--seed-worker"]:
        seed_worker(int(sys.argv[2]),Path(sys.argv[3]))
    else:
        main()
