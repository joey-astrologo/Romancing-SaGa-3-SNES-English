"""Visit the other pub callers through the table's in-memory interaction ID."""
import ctypes
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys
from unittest.mock import patch
from . import cumin_travel_run as run
from .remaster import check

w,t=run.w,run.t
pub=w.pub
# The actor record at DB52 belongs to the table directly in front of the player.
# The first two scripts test the departure. The other three also lead to menus.
CALLS=(
    (0x465,0,0x492),(0x465,4,0x492),
    (0x46e,0,0x490),(0x46e,4,0x490),(0x46e,5,0x490),
    (0x477,4,0x490),(0x477,4,0x492),
    (0x482,0,0x490),(0x482,0,0x492),
    (0x477,0,0x490),(0x477,0,0x492))
SLOTS={0:0,4:2,5:1}


def flags(voice,key):
    b=bytearray(t.h('110100'))
    slot=SLOTS[voice]
    if slot==0:
        b[0]=0xc1
    elif slot==1:
        b[0]=0x1c
    else:
        b[1]=0xc1
    if key==0x490:
        b[1]=b[1]&240|10
    else:
        b[2]=0xa0
    return bytes(b)


def menu(caller,voice):
    return {(0x477,4):5,(0x477,0):10,(0x482,0):3}.get((caller,voice))


def schedule(caller,voice,gap,choice):
    count={0x465:6,0x46e:6,0x482:4,0x477:8 if voice else 11}[caller]
    if choice:
        count=10 if voice==4 else menu(caller,voice)
    return [79465+gap*i for i in range(1,count+1)]


def shots(caller,voice,gap,choice):
    steps=schedule(caller,voice,gap,choice)
    return {**{n-15:f'page{i}'for i,n in enumerate(steps)},steps[-1]+240:'end'}


def worker(digest,caller,voice,key,gap,choice,state):
    choice=int(choice)
    caller,voice,key,gap=map(int,(caller,voice,key,gap))
    check((caller,voice,key)in CALLS and gap in w.GAPS,'Unexpected caller')
    lib=pub.a.library()
    frames=shots(caller,voice,gap,choice)
    steps=schedule(caller,voice,gap,choice)
    def keys(n,_,old):
        ram=lib.retro_get_memory_data(2)
        if n==79465:
            check(ctypes.string_at(ram+0xdb52,2)==t.h('0488')and ctypes.string_at(ram+0xf482,3)==t.h('1a01c0')
                  and ctypes.string_at(ram+0xf4be,1)==b'\x03','Wrong pub')
            slot=SLOTS[voice]
            ctypes.memmove(ram+0xdb52,caller.to_bytes(2,'big'),2)
            ctypes.memmove(ram+0xf482,flags(voice,key),3)
            ctypes.memmove(ram+0xf4be,bytes([voice]),1)
            ctypes.memmove(ram+0xf000,bytes([slot]),1)
            ctypes.memmove(ram+0xf300,t.r.rom_bytes()[0x3d1480+8*slot:0x3d1488+8*slot],8)
        if n in (79463,79474,max(frames))or n in steps:
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(ram+0xf000,1280))
        if choice and 47<steps[menu(caller,voice)-1]-n<=50:
            return pub.a.CORE.DOWN
        if any(k<=n<k+3 for k in (79465,*steps)):
            return 8
    with patch.object(pub,'ENTRY',w.v.TURN),patch.object(pub,'buttons',keys),patch.object(pub,'shots',return_value=frames):
        pub.worker(digest,'stock',state)


def folder(root,caller,voice,key,gap,choice):
    return root/f'{caller:03x}-{t.show.NAMES[voice]}-{key:03x}'/str(gap)/str(choice)


def capture(d,cart,caller,voice,key,gap,choice):
    state=t.previous.ROOT/'trial/walk/turn.bin'
    pub.h._capture(folder(d,caller,voice,key,gap,choice),cart,t.r.sha(cart),str(caller),str(voice),str(key),
                   str(gap),str(choice),str(state.resolve()),module='tools.cumin_travel_calls')


def cases(gaps=w.GAPS):
    for gap in gaps:
        for case in CALLS:
            for choice in range(2 if menu(*case[:2])else 1):
                yield (*case,gap,choice)


def record(root,gaps=w.GAPS):
    base=t.parent()
    trial=t.build(base)
    check(t.r.sha(trial)==run.SHA,'Changed trial')
    root.mkdir(parents=True)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/side,cart,*case)for case in cases(gaps)
              for side,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
