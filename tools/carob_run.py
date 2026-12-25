"""Paired Loanne table visits starting from the same assisted turn."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from . import carob as c,cumin_travel_calls as calls
from .remaster import check

pub,w,t=calls.pub,calls.w,c.t
NAMES=('stock','I','W','Li','WW','Luna','Julian','JulianA','WWWWWWWW')


def encoded(name):
    return c.r.rom_bytes()[0x3d1480:0x3d1488]if name=='stock'else w.v.camp_widths.encoded(name)


def flags(key):
    return c.h('c10100')if key==0x493 else calls.flags(0,key)


def plan(key,gap,choice,caller,trial):
    steps=calls.schedule(caller,0,gap,choice)
    index=calls.menu(caller,0)-1
    down=steps[index]-50 if choice else None
    shots={n-15:f'page{i}'for i,n in enumerate(steps)}
    if key==0x493 and not trial:
        steps.pop(index-1)
    shots[steps[-1]+240]='end'
    return steps,shots,down


def worker(digest,key,name,gap,choice,caller,side,state,first=None):
    caller=int(caller)
    key,gap,choice=map(int,(key,gap,choice))
    check(key in (0x490,0x492,0x493)and gap in w.GAPS and name in NAMES and choice in(0,1),'Unexpected table')
    if first is None:
        steps,frames,down=plan(key,gap,choice,caller,side=="trial")
        downs=[down]if down else []
    else:
        steps,frames,downs=first
    lib=pub.a.library()
    def keys(n,_,old):
        ram=lib.retro_get_memory_data(2)
        if n==79465:
            check(ctypes.string_at(ram+0xdb52,2)==c.h('0488')and ctypes.string_at(ram+0xf482,3)==c.h('1a01c0')
                  and ctypes.string_at(ram+0xf4be,1)==b'\x03','Wrong pub')
            for offset,data in [(0xdb52,caller.to_bytes(2,'big')),(0xf482,flags(key)),(0xf4be,b'\0'),(0xf000,b'\0'),(0xf300,encoded(name))]:
                ctypes.memmove(ram+offset,data,len(data))
        if n in (79463,79474,max(frames))or n in steps:
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(ram+0xf000,1280))
        if any(d<=n<d+3 for d in downs):
            return pub.a.CORE.DOWN
        if any(k<=n<k+3 for k in (79465,*steps)):
            return 8
    with patch.object(pub,'ENTRY',w.v.TURN),patch.object(pub,'buttons',keys),patch.object(pub,'shots',return_value=frames):
        pub.worker(digest,'stock',state)


def rel(key,name,gap,choice,caller):
    return f'{caller:03x}/{key:03x}/{name}/{gap}/{choice}'


def capture(root,cart,key,name,gap,choice,caller):
    state=t.previous.ROOT/'trial/walk/turn.bin'
    pub.h._capture(root/rel(key,name,gap,choice,caller),cart,c.r.sha(cart),str(key),name,str(gap),str(choice),str(caller),root.name,str(state.resolve()),
                   module='tools.carob_run')


def cases(names=NAMES,gaps=w.GAPS):
    for caller in (0x482,0x477):
        for k in (0x493,0x490,0x492):
            for n in names if caller==0x482 else ('stock',):
                for g in gaps:
                    for o in (0,1):
                        yield k,n,g,o,caller


def record(root,names=NAMES,gaps=w.GAPS):
    base=c.parent()
    trial=c.build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/side,cart,*case)for case in cases(names,gaps)for side,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
