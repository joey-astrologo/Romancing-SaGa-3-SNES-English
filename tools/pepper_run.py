"""Run both Loanne menus on Carob and Pepper from the same pub checkpoint."""
from concurrent.futures import ThreadPoolExecutor
import sys
from . import pepper as p
from .remaster import check

u=p.previous.run
ROOT=p.ROOT/'paired'


def plan(first,choice,gap):
    steps=u.calls.schedule(0x477,0,gap,choice)
    downs=[]
    if first:
        downs.append(steps[4]-50)
        steps.pop(5)
    if choice:
        downs.append(79465+10*gap-50)
    shots={n-15:f'page{(n-79465)//gap-1}'for n in steps}
    shots[steps[-1]+240]='end'
    return steps,shots,downs


def worker(digest,key,name,gap,first,choice,side,state):
    u.worker(digest,key,name,gap,choice,0x477,side,state,plan(int(first),int(choice),int(gap)))


def rel(key,name,gap,first,choice):
    return f'{key:x}/{name}/{gap}/{first}{choice}'


def capture(root,cart,key,name,gap,first,choice):
    state=p.c.t.previous.ROOT/'trial/walk/turn.bin'
    u.pub.h._capture(root/rel(key,name,gap,first,choice),cart,p.r.sha(cart),str(key),name,str(gap),str(first),
                     str(choice),root.name,str(state.resolve()),module='tools.pepper_run')


def cases(full=True):
    for first in (1,0):
        for key in (0x493,0x490,0x492)if full else (0x493,):
            for gap in u.w.GAPS if full else (150,):
                for name in u.NAMES if full and first and key==0x493 else ('stock','JulianA','WWWWWWWW')if full and first else ('stock',):
                    for choice in (0,1):
                        yield key,name,gap,first,choice


def record(root=ROOT,full=True):
    base=p.parent()
    trial=p.build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    print(p.r.sha(trial),flush=True)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/side,cart,*case)for case in cases(full)
              for side,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()
    if full:
        u.pub.p.probes(root,trial)


if __name__=='__main__':
    worker(*sys.argv[1:])


def sarah(root=ROOT):
    trial=p.build(p.parent())
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(u.capture,root/'sarah/trial',trial,k,n,150,o,0x482)
              for k in (0x490,0x492,0x493)for n in ('stock','JulianA','WWWWWWWW')for o in (0,1)]
        for job in jobs:
            job.result()
