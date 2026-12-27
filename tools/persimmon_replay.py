"""Replay the four original Sitrep schedules from the retained pre-menu state."""
import ctypes
import os
from pathlib import Path
from unittest.mock import patch
import subprocess
import sys
import tempfile

from . import army_sitrep as s, persimmon_scene as scene
from .remaster import check
r,core=scene.r,s.CORE
START=s.CHECKPOINT
RUNS=((0,51010),(39514,51630),(39526,43000),(39525,51630))
SHOTS=(39664,39914,40120,40370,40500,42636,43000,46000,49000,50997)


def folder(cart):
    return scene.ROOT/r.sha(cart)[:8]/'campaign'


def worker(digest):
    image=Path('test.sfc')
    check(r.sha(image.read_bytes())==digest,'Wrong replay ROM')
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    lib.retro_unserialize.argtypes=(ctypes.c_void_p,ctypes.c_size_t)
    lib.retro_unserialize.restype=ctypes.c_bool
    state=(s.ROOT/'checkpoint.bin').read_bytes()
    check(r.sha(state)==s.STATE,'Unexpected camp state')
    keys=s.army.inputs()[0]
    plan=[None,None]
    frames={}
    for pulse,last in RUNS:
        for t in range(START,last+1):
            if t in SHOTS and (not pulse or t==43000 or t>=49000) or t in (45205,45335,47440,49840,50276,51630):
                frames[len(plan)]=f'{pulse}-{t}.png'
            plan.append((pulse,t))
    def command(n,hero):
        if n<2:
            return None
        press,t=plan[n]
        if t==START:
            check(lib.retro_unserialize(state,len(state)),'Could not restore camp state')
        ptr=lib.retro_get_memory_data(2)
        def read(pos,size):
            return ctypes.string_at(ptr+pos,size)
        # Before this input. 7F holds the troop data during combat.
        if t<=40400 or t>=49000:
            print(press,t,read(0xd51b,2)[::-1].hex(),read(0x78,3)[::-1].hex(),
                  r.sha(read(0xf000,0x500)),file=fields)
        if t>=40376:
            print(press,t,read(0x361,2).hex(),read(0xf30d,1).hex(),
                  r.sha(read(0x10000,65536)),r.sha(read(0xf000,0x500)),file=battle)
        return core.A if press<=t<press+5 else keys[t-s.army.FIRST]
    shots={len(plan)-1:'final'}
    with open('field.tsv','w')as fields,open('battle.tsv','w')as battle,\
         patch.dict(core.NATURAL,{'khalid':shots}),patch.object(core,'button',command),\
         patch.object(core,'natural_shots',return_value=shots):
        core.run(r.CORES/'snes9x_libretro.dylib',image.resolve(),r.fills()['FF'],'khalid',extra_frames=frames)


def capture(cart):
    target=folder(cart)
    digest=r.sha(cart)
    marker=target/'sha256.txt'
    if marker.exists():
        check(marker.read_text()==digest,'Wrong army cache')
        return
    target.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        path=Path(tmp)/'test.sfc'
        path.write_bytes(cart)
        subprocess.run([sys.executable,'-B','-m','tools.persimmon_replay',digest],check=True,cwd=tmp,
                       env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        for f in Path(tmp).iterdir():
            if f.suffix in ('.tsv','.png'):
                f.rename(target/f.name)
    marker.write_text(digest)


if __name__=='__main__':
    worker(sys.argv[1])
