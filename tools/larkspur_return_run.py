"""Two controller walks from Julian's cave and four assisted continuations."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import ctypes
import json
import sys
from . import larkspur_return as s,larkspur_rescue_run as u
from .remaster import check

r,walk=s.r,u.walk
ENTRY={'pair':145865,'trio':146780,'julian':149178,'julian3':149524,'monika':150078,'monika3':150424}
NATURAL=('pair','trio')
CAVE='d37 l29 u23 l93 w105 r7 u61 w110 '
PATHS={
    'pair':'d35 l101 u127 l167 w104 l103 u80 w140 l24 u96 l142 d172 l120 w5',
    'trio':'l58 d21 a3 w166 a3 w156 a3 w126 d3 w25 a3 p267 l26 u128 l167 w104 l103 u80 w330 l24 u96 l142 d172 l120 w5'}
NAMES=('stock','typed','Luna','I','WWWWWWWW')


def three(route):
    return route=='trio'or route.endswith('3')


def role(route):
    return 'monika_pair'if route.startswith('monika')else'julian_pair'


@lru_cache(maxsize=6)
def approach(route):
    start=ENTRY[route]
    if route in NATURAL:
        keys=u.plan('rescue')[0]+u.u.move(CAVE+PATHS[route])
    else:
        keys=u.plan(role(route))[0]+u.u.move('p4200')
    check(len(keys)>=start and keys[start-1]in (255,6,8),'Wrong approach')
    return keys[:start]


def worker(digest,path,opts,route,name):
    prev=None
    def prepare(t,ptr):
        nonlocal prev
        if t==u.FAR and route not in NATURAL:
            for k,v in u.changes(role(route),'stock').items():
                ctypes.memmove(ptr+k,v,len(v))
        if route.endswith('3'):
            if prev is not None:
                ctypes.memmove(ptr+0xf319,prev,1)
                prev=None
            if ctypes.string_at(ptr+0x78,3)==s.h('786e43'):
                prev=ctypes.string_at(ptr+0xf319,1)
                ctypes.memmove(ptr+0xf319,b'\x03',1)
        if t==ENTRY[route]:
            who=6 if route.startswith('monika')else 0
            check(ctypes.string_at(ptr+0xf300,8)==u.q.names.encoded(who,'stock'),'Wrong audience lead')
            if name!='stock':
                ctypes.memmove(ptr+0xf300,u.q.names.encoded(who,name),8)
    walk.worker(digest,path,opts,before_sample=prepare)


def checkpoint(route):
    return s.ROOT/'approach'/route/f's{ENTRY[route]-1}.bin'


def start(route,name):
    if name!='stock':
        return ENTRY[route]-1,checkpoint(route)
    return (u.u.START,u.u.STATE)if route in NATURAL else(u.FAR,u.state('julian','stock'))


@lru_cache(maxsize=12)
def plan(route,en=True):
    first=ENTRY[route]+390
    taps=[first+180*j for j in range(4)]
    if three(route):
        taps.extend((taps[-1]+300,taps[-1]+480))
    data=bytearray(approach(route)+bytes([255])*(taps[-1]+300-ENTRY[route]))
    shots=[]
    for index,t in enumerate(taps):
        if not en and index in (1,2,4):
            continue
        data[t:t+3]=bytes([8])*3
        shots.append(t-35)
    return bytes(data),shots


def capture(folder,cart,route,name='stock',en=True,*,prep=False):
    lo,state=start(route,name)
    entry=ENTRY[route]
    keys,shots=(approach(route)+bytes([255])*12,[])if prep else plan(route,en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(keys)
    opts=dict(lo=lo,state=str(state.resolve()),shots=[*shots,len(keys)],checkpoints=[entry-1]if prep else [],
              ram=[lo,entry,*shots],sha=r.sha(keys))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),route,name,
                           module='tools.larkspur_return_run')


def cases():
    for role in ENTRY:
        for name in NAMES if role in ('pair','monika')else ('stock',):
            yield role,name


def record(folder,cart,en=True,*,selected=None,prep=False):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/k if prep else folder/k/w,cart,k,w,en,prep=prep)for k,w in (selected or cases())]
        for job in jobs:
            job.result()


def checkpoints():
    record(s.ROOT/'approach',s.b.read(),selected=[(k,'stock')for k in ENTRY],prep=True)


def paired(root,base,trial,*,selected=None):
    record(root/'control',base,False,selected=selected)
    record(root/'trial',trial,selected=selected)


if __name__=='__main__':
    worker(*sys.argv[1:])
