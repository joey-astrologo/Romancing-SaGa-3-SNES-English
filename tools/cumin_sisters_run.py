"""Table checkpoint studies. The selected flags and player slot are temporary."""
import ctypes
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys
from unittest.mock import patch
from . import cumin_sisters as s
from .remaster import check

v,pub=s.c.visit,s.c.visit.pub
ACTORS={'Sarah':2,'Ellen':1}
NAMES=('stock','I','W','Li','WW','Luna','typed','WWWWWWWW')
GAPS=(150,225)


def times(hero,gap,trial):
    times=[79465+gap*i for i in range(2,9)]
    if hero=='Sarah':
        if not trial:
            times.pop(3)
        times.pop()
    return times


def shots(hero,gap,trial):
    steps=times(hero,gap,trial)
    return {**{n-15:'page'+str(i) for i,n in enumerate(steps)},steps[-1]+240:'end'}


def encoded(hero,name):
    slot=ACTORS[hero]
    if name=='stock':
        return s.h({'Ellen':'85abae5050505050','Sarah':'8ca8505050505050'}[hero])
    return v.camp_widths.encoded(hero if name=='typed' else name)


def worker(digest,side,hero,name,gap,path,state,voice=None):
    gap=int(gap)
    trial=side=='trial'
    check(name in NAMES and hero in ACTORS and path in ('ordinary','tom','khalid') and gap in GAPS,'Bad route')
    steps=times(hero,gap,trial)
    frames=shots(hero,gap,trial)
    lib=pub.a.library()
    def keys(n,mode,old):
        ram=lib.retro_get_memory_data(2)
        if n==79465:
            check(ctypes.string_at(ram+0xf482,3)==s.h('1a01c0')and ctypes.string_at(ram+0xf000,1)==b'\x04',
                  'Wrong party')
            if voice is not None:
                check(0<=int(voice)<8 and ctypes.string_at(ram+0xf4be,1)==b'\x03','Wrong starting voice')
                ctypes.memmove(ram+0xf4be,bytes([int(voice)]),1)
            ctypes.memmove(ram+0xf482,s.h('1ac000'if hero=='Sarah'else'1c0100'),3)
            ctypes.memmove(ram+0xf000,bytes([ACTORS[hero]]),1)
            ctypes.memmove(ram+0xf300,encoded(hero,name),8)
        if n==79472:
            check(ctypes.string_at(ram+0xd51b,2)==s.h('9104'),'Shared announcement missed')
            ctypes.memmove(ram+0xf482,s.h(dict(ordinary='1a01c0',tom='1a0ac0',khalid='1a01a0')[path]),3)
        if n in (79463,79474,steps[-1]-10,max(frames)):
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(ram+0xf000,1280))
        if any(k<=n<k+3 for k in (79465,*steps)):
            return 8
    with patch.object(pub,'ENTRY',v.TURN),patch.object(pub,'buttons',keys),patch.object(pub,'shots',return_value=frames):
        pub.worker(digest,name,state)


def capture(d,cart,side,hero,name='stock',gap=150,path='ordinary'):
    state=s.previous.ROOT/'trial/walk/turn.bin'
    pub.h._capture(d,cart,s.r.sha(cart),side,hero,name,str(gap),path,str(state.resolve()),module='tools.cumin_sisters_run')


def replay(root,names=NAMES,gaps=GAPS,paths=('ordinary',)):
    base=s.parent()
    trial=s.build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/side/hero/path/str(gap)/name,cart,side,hero,name,gap,path)
              for name in names for hero in ACTORS for path in paths for gap in gaps
              for side,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
