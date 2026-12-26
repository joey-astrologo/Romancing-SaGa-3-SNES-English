"""Follow the Godwin rescue alternatives through the two dark-room branches."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import ctypes
import json
import sys
from . import larkspur_dark as s,larkspur_return_run as u
from .remaster import check

r,walk,v=s.r,u.walk,u.u
ROUTES=('julian','monika','julian3','monika3')
NAMES=('stock','typed','Luna','I','WWWWWWWW')
START=v.FAR


def lead(route):
    return 6 if route.startswith('monika')else 0


def steps(route):
    tick=147260+(900 if lead(route)else 0)
    items={}
    for k,layout in s.LAYOUT.items():
        if k>=48000 or(k>=47784 and not u.three(route))or(47598<=k<47784 and u.three(route)):
            continue
        for j in range(layout.count('/')):
            if(k,j)in ((47598,0),(47784,0),(47961,0),(47826,0),(47713,0),(47890,0)):
                tick+=160
            if(k,j)==(47577,0):
                tick+=90
            if(k,j)==(47648,0):
                tick+=280
            if(k,j)==(47784,1):
                tick+=140
            items[k,j]=tick
            tick+=180
    return items


def palace(route):
    start=(152754 if u.three(route)else 151838)+(900 if lead(route)else 0)
    return [start+t for t in ((390,570,750,930,1230,1410)if u.three(route)else(390,570,750,930))]


@lru_cache(maxsize=12)
def plan(route,en):
    ticks=steps(route)
    base=v.plan(u.role(route))[0]
    extra=palace(route)
    tape=bytearray(base+bytes([255])*(extra[-1]+300-len(base)))
    presses=dict(ticks)
    if not en:
        for key in ((47635,0),(47692,1),(47866,0)):
            presses.pop(key,None)
        if u.three(route):
            presses[47784,2]=ticks[47784,0]+140
    for t in [*presses.values(),*extra]:
        tape[t:t+3]=bytes([8])*3
    timed=[ticks[47547,0]+120]
    if u.three(route):
        timed.extend(ticks[47917,2]+j for j in (75,185))
    else:
        timed.extend(ticks[47713,0]+k for k in (55,185,312))
    return bytes(tape),sorted([t-40 for t in [*presses.values(),*extra]]+timed)


def worker(digest,path,opts,route,name,choice):
    prev=None
    def setup(t,ptr):
        nonlocal prev
        if t==START:
            check(r.sha(ctypes.string_at(ptr,131072))==v.STARTS[START][2],'Wrong flame state')
            for addr,raw in v.changes(u.role(route),'stock').items():
                ctypes.memmove(ptr+addr,raw,len(raw))
        if t==146360+(900 if lead(route)else 0):
            check(ctypes.string_at(ptr+0xf300,8)==v.q.names.encoded(lead(route),'stock'),'Different hero')
            if name!='stock':
                ctypes.memmove(ptr+0xf300,v.q.names.encoded(lead(route),name),8)
        if u.three(route):
            if prev is not None:
                ctypes.memmove(ptr+0xf319,prev,1)
                prev=None
            if ctypes.string_at(ptr+0x78,3)==int(choice).to_bytes(3,'little'):
                prev=ctypes.string_at(ptr+0xf319,1)
                ctypes.memmove(ptr+0xf319,b'\x03',1)
    walk.worker(digest,path,opts,before_sample=setup)


@lru_cache(maxsize=1)
def choice_pc():
    return s.event(s.parent())['choice']


def difference(route,name):
    """Extra Japanese lookup ticks after 47713 compared with its stock name."""
    if u.three(route):
        return 0
    actor=lead(route)
    def length(tag):
        return len(v.q.names.encoded(actor,tag).rstrip(b'\x50'))
    return (length(name)-length('stock'))*(2 if actor else 1)


def controls(route,name,en,aligned):
    tape,shots=plan(route,en)
    if not aligned:
        return tape,shots
    delta=difference(route,name)
    check(not en and delta,'No alignment needed')
    tick=steps(route)[47713,0]
    data=bytearray(tape)
    data[tick:tick+3]=bytes([255])*3
    data[tick-delta:tick-delta+3]=bytes([8])*3
    return bytes(data),shots


def capture(folder,cart,route,name='stock',en=True,*,aligned=False):
    tape,shots=controls(route,name,en,aligned)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(tape)
    opts=dict(lo=START,state=str(v.state('julian','stock').resolve()),shots=[*shots,len(tape)],
              ram=[START,*shots,len(tape)-1],checkpoints=[steps(route)[47692,2]-8] if route=='monika'and name=='stock'and en else [],sha=r.sha(tape))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),route,name,
                            str(choice_pc()if en else 0x436e78),module='tools.larkspur_dark_run')


def record(folder,cart,en=True,*,names=NAMES,routes=ROUTES):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/k/w,cart,k,w,en)for w in names for k in routes]
        for j in jobs:j.result()


def align(root=s.FINAL):
    """Same source control, move only the final advance before the audience."""
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/'align'/k/w,s.parent(),k,w,False,aligned=True)
              for k in ROUTES for w in NAMES if difference(k,w)]
        for j in jobs:j.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
