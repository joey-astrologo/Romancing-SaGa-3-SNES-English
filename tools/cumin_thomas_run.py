"""Assisted Thomas caller and live-name tests from the controller walk."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from . import cumin_thomas as t
from .remaster import check

r,c=t.r,t.c
v,pub=c.visit,c.visit.pub
NAMES=('stock','I','W','Li','WW','Luna','Thomas','WWWWWWWW')


def times(gap):
    return [79465+gap*i for i in range(2,8)]


def shots(gap):
    return {**{n-15:'page'+str(i)for i,n in enumerate(times(gap))},times(gap)[-1]+240:'end'}


def worker(digest,name,gap,state):
    gap=int(gap)
    check(name in NAMES and gap in (150,225),'Unexpected case')
    lib=pub.a.library()
    frames=shots(gap)
    def keys(n,mode,old):
        ram=lib.retro_get_memory_data(2)
        if n==79465:
            check(ctypes.string_at(ram+0xf482,3)==t.h('1a01c0') and ctypes.string_at(ram+0xf000,1)==b'\x04',
                  'Unexpected checkpoint')
            ctypes.memmove(ram+0xf482,t.h('1a0c00'),3)
            ctypes.memmove(ram+0xf000,b'\x03',1)
            raw=t.h('95e5a08e50505050')if name=='stock'else v.camp_widths.encoded(name)
            ctypes.memmove(ram+0xf300,raw,8)
        if n==79472:
            check(ctypes.string_at(ram+0xd51b,2)==t.h('9104'),'Wrong caller')
            ctypes.memmove(ram+0xf482,t.h('1a01c0'),3)
        if n in (79463,79474,times(gap)[-1]-10,max(frames)):
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(ram+0xf000,1280))
        if any(k<=n<k+3 for k in (79465,*times(gap))):
            return 8
    with patch.object(pub,'ENTRY',v.TURN),patch.object(pub,'buttons',keys),patch.object(pub,'shots',return_value=frames):
        pub.worker(digest,name,state)


def capture(folder,cart,name='stock',gap=150):
    state=c.ROOT/'julian/trial/walk/turn.bin'
    pub.h._capture(folder,cart,r.sha(cart),name,str(gap),str(state.resolve()),module='tools.cumin_thomas_run')


def replay(root,names=NAMES,gaps=(150,225)):
    base=c.read()
    trial=t.build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/tag/str(gap)/name,cart,name,gap)
              for name in names for gap in gaps for tag,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
