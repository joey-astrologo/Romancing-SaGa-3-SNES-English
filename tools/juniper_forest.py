"""Observe controller-only openings, comparing battle and item state on every frame."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zlib

from . import field_dialogue as field, regression as r
from .remaster import check

ROOT=r.WORK/"juniper-forest"
FIRST=3300
LAST=28600
# Start with the entire field party, names, wallet, inventory and story flags.
# The other slices cover the active event, combat records and RNG cursor.
SLICES=((0xF000,0xF500),(0xD51B,0xD522),(0xD0A7,0xD0A9),(0xD9AA,0xD9AE),
        (0x76,0x7D),(0x914,0x916),(0x2000,0x2580))
SIZE=sum(b-a for a,b in SLICES)
HOLD={"julian":5940,"khalid":4410}


def inputs(t,hero,mode):
    if mode=="arrival":
        # Give the new 84C text ten additional input intervals at the last
        # shared stop before the original transition to the forest.
        pause={"julian":8490,"khalid":6960}[hero]
        if pause<=t<pause+300:
            return None
    if mode=="wait" and HOLD[hero]<=t<HOLD[hero]+60:
        return None
    if mode=="early" and t>=field.WALK[hero]-60:
        return field.press(t+60,hero)
    return field.press(t,hero)


def shots(hero,mode):
    delta=60 if mode=="early" else 0
    enter=(10953 if hero=="julian" else 9559)-delta
    return {FIRST:"intro",enter-420:"walk",enter+35:"exit",enter+1490:"fight",
            enter+3270:"battle",LAST:"camp"}


def worker(hero,mode):
    core=field.core
    ram=None
    sample=core.opening_state
    compressor=zlib.compressobj(level=1)
    def observe(ptr):
        nonlocal ram
        ram=ptr
        return sample(ptr)
    def record(t,route):
        if ram:
            state=b"".join(ctypes.string_at(ram+a,b-a) for a,b in SLICES)
            log.write(compressor.compress(state))
        return inputs(t,hero,mode)
    with open("states.z","wb") as log, patch.dict(core.NATURAL,{hero:shots(hero,mode)}), \
            patch.object(core,"button",record), patch.object(core,"opening_state",observe):
        core.run(r.CORES/"snes9x_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],hero)
        log.write(compressor.flush())


def capture(folder,image,hero,mode):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        path=Path(temp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"run.log").open("w") as output:
            subprocess.run([sys.executable,"-B","-m","tools.juniper_forest",hero,mode],
                           cwd=temp,stdout=output,stderr=subprocess.STDOUT,check=True,timeout=180,
                           env=dict(os.environ,HOME=temp,RS3_CORES=str(r.CORES),PYTHONPATH=str(r.ROOT)))
        check(path.read_bytes()==image,"Cartridge changed")
        for file in Path(temp).iterdir():
            if file.suffix in (".json",".png",".z"):
                file.rename(folder/file.name)
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")


def images(parent):
    from . import juniper_merge, rowan_expansion
    return dict(rowan=parent[1],aligned=rowan_expansion.relocate(parent,align_miss=True)[0],
                camp=juniper_merge.build(parent,align=True),
                full=juniper_merge.build(parent,tavern=True,align=True))


def replay(root,roms):
    tasks=[(root/key/hero,roms["full" if key=="early" else key],hero,
            {"full":"wait","early":"early"}.get(key,"normal"))
           for key in ("rowan","full","camp","aligned","early") for hero in HOLD]
    with ThreadPoolExecutor(2) as pool:
        pending=[pool.submit(capture,*task) for task in tasks]
        for task,future in zip(tasks,pending):
            future.result()
            print(task[0],flush=True)


def read(folder,digest,hero,mode):
    check((folder/"sha256.txt").read_text().strip()==digest,"Wrong forest image")
    info=json.loads((folder/"core.json").read_text())
    tags=shots(hero,mode)
    check(info["route"]==hero and info["core"]=="Snes9x" and info["frames"]==LAST
          and info["captures"]=={str(f):tag for f,tag in tags.items()},"Wrong replay")
    data=zlib.decompress((folder/"states.z").read_bytes())
    check(len(data)==SIZE*(LAST-FIRST),"Missing state records")
    for t in tags:
        if t==LAST:
            continue
        off=(t-FIRST)*SIZE
        check(data[off]==field.HEROES[hero][1] and
              int.from_bytes(data[off+1280:off+1282],"little")==int(info["state"][str(t)]["event"],16),
              "Wrong actor or event")
    return memoryview(data)


def compare(a,b,start):
    # Both versions still retain the last tavern name's return address in
    # the inactive stack slot for 329 frames. Check both values explicitly.
    off=(start-FIRST)*SIZE
    for t in range(329):
        u=off+t*SIZE
        slot=u+1282
        check(a[u:slot]==b[u:slot] and a[slot+5:u+SIZE]==b[slot+5:u+SIZE] and
              a[slot:slot+5]==bytes.fromhex("28e8fc3de9") and
              b[slot:slot+5]==bytes.fromhex("04e7fc37e9"),"Unexpected state after the tavern")
    tail=off+329*SIZE
    check(a[tail:]==b[tail:],"Forest or camp state drift")


def supplies(s,hero):
    julian=hero=="julian"
    event=(0x853 if julian else 0x859).to_bytes(2,"little")
    start=next(i for i in range(0,len(s),SIZE) if s[i+1280:i+1282]==event)
    changes=[]
    for i in range(start,len(s),SIZE):
        bag=bytes(s[i+0x32a:i+0x36a])
        if not changes or changes[-1][1]!=bag:
            changes.append(((i-start)//SIZE,bag))
    bag=bytearray.fromhex("ff00ff00f100")+bytearray(58)
    expected=[(0,bytes(bag))]
    amounts=((0,5),(0x50,3),(0x90,3),(9,1),(5,1),(6,3)) if julian else ((0,4),(1,2))
    for j,(k,count) in enumerate(amounts):
        for qty in range(1,count+1):
            bag[2*j:2*j+2]=bytes([k,qty])
            expected.append(((26 if julian else 23)+len(expected),bytes(bag)))
    check(changes==expected,"Unexpected camp supplies or quantities")
    return dict(start=FIRST+start//SIZE,grants=len(changes)-1,final=bag.hex())


def verify_pair(root,hero,reference,candidate,roms):
    a,b=root/reference/hero,root/candidate/hero
    before=read(a,r.sha(roms[reference]),hero,"normal")
    after=read(b,r.sha(roms[candidate]),hero,"wait")
    first=6038 if hero=="julian" else 4508
    offset=(first-FIRST)*SIZE+1280
    check(before[offset:offset+2]==b"\x4c\x08" and before[offset-SIZE:offset+2-SIZE]==b"\x4a\x08",
          "Missed tavern exit")
    compare(before,after,first)
    for x in shots(hero,"wait").values():
        check((a/(x+".png")).read_bytes()==(b/(x+".png")).read_bytes(),"Changed "+x+" screenshot")
    return dict(first=first,last=LAST-1,frames=LAST-first,bytes_per_frame=SIZE,
                inventory=supplies(after,hero),screens=len(shots(hero,"wait")))


def verify(root,roms,reference,candidate):
    return dict(reference=r.sha(roms[reference]),candidate=r.sha(roms[candidate]),
                routes={hero:verify_pair(root,hero,reference,candidate,roms) for hero in HOLD})


if __name__=="__main__":
    worker(*sys.argv[1:])
