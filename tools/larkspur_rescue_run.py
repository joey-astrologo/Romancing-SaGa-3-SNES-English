"""Reach Monika by controller, isolate the two Godwin branches after the flame."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import ctypes
import json
import sys
from . import larkspur_cave_run as u,larkspur_rescue as s
from .remaster import check

r,q,walk=s.r,u.q,u.walk
COMMON='r50 u55 r32 u85 l52 u138 r160 d155 r15 u54 r58 w130 r214 d142'
CAVE='r114 u73 w120 d13 r32 u26 w147 r108 d32 a3 w125 r65 u37 a3 w95'
DEEP=('l80 d265 w68 r45 d150 w50 u12 r122 d188 w110 l44 d105 r95 w120 r21 u45 w120 '
      'd60 l38 d45 l43 u25 l110 w5 l96 d14 l52 u65 w117 l60 w175 l30 d39 l63 d110 r176 w8 d96 r155 w7')
NEAR,FAR=143197,145433
STARTS={NEAR:('step1','ff8ef8cdb1a6d3c57bada2f1acd5360acf31061581e8eff51b9f3ca00bfe66e3',
              '3503881306428c7492590d1a79629fe5b9aa9f9ad53dced103a4edfcfad241f4'),
        FAR:('p4','e5fe571f1f63fef311f5c2cf43b42cf4a7a506ece776fb11226de3b033d9aa15',
             '7db6d3f7d90fb7335d870035ceb32abaac001eb5da87331abd51fbdc1251febe')}
ROLES=('julian','monika','julian_pair','monika_pair')
NATURAL=('walk','rescue')
NAMES=('stock','typed','Luna','I','WWWWWWWW')


def start(route,name):
    return u.START if route in NATURAL and name=='stock'else NEAR if route=='rescue'else FAR


def state(route,name):
    tick=start(route,name)
    if tick==u.START:
        return u.STATE
    key,sha,_=STARTS[tick]
    path=u.s.ROOT/key/f's{tick}.bin'
    check(r.sha(path.read_bytes())==sha,'Changed cave state')
    return path


def changes(route,name):
    if route=='walk':
        return {}
    if route=='rescue':
        return {0xf300:q.names.encoded(0,name)}if name!='stock'else {}
    # Move the fixed blocking flame two tiles to the right for dialogue tests.
    opts={0xda2a:bytes([216])}
    if route.startswith('monika'):
        opts.update({0xf482:bytes([0xa0 if route.endswith('_pair')else 0]),0xf485:bytes([0xc0]),
                     0xf000:bytes([6]),0xf300:q.names.encoded(6,'stock')})
    elif route.endswith('_pair'):
        opts[0xf485]=bytes([0xa0])
    return opts


@lru_cache(maxsize=2)
def approach(near):
    return u.prefix_keys()+u.move(COMMON+' '+(CAVE if near else DEEP))


@lru_cache(maxsize=16)
def plan(route,en=True):
    check(route in (*ROLES,*NATURAL),'Wrong route')
    near=route=='rescue'
    base=approach(near)
    check(len(base)==(NEAR if near else FAR),'Wrong walk')
    if route=='walk':
        return base+u.move('d65 r117 w141 l3 w31 w10'),[142204,143844,144749,FAR]
    if near:
        base+=u.move('u5 r9 a3')
        taps=[143390,143570,143750]
    else:
        base+=u.move('d40 r162 w22 r60 u96 a3')
        taps=[145970+180*k for k in range(9 if route.startswith('monika')else 4)]
    tape=bytearray(base+bytes([255])*(taps[-1]+(130 if route.endswith('_pair')else 245)-len(base)))
    shots=[]
    for tick in taps:
        if near and en and tick==143570:
            continue
        tape[tick:tick+3]=bytes([8])*3
        shots.append(tick-30)
    return bytes(tape),shots


def worker(digest,path,opts,route,name):
    tick=start(route,name)
    def setup(t,ptr):
        if t==tick:
            ram=r.sha(ctypes.string_at(ptr,131072))
            check(ram==(u.RAM_SHA if tick==u.START else STARTS[tick][2]),'Wrong cave state')
            for addr,data in changes(route,name).items():
                ctypes.memmove(ptr+addr,data,len(data))
    walk.worker(digest,path,opts,before_sample=setup)


def capture(folder,cart,route,name,en=True):
    data,shots=plan(route,en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=start(route,name),state=str(state(route,name).resolve()),shots=[*shots,len(data)],checkpoints=[],
              ram=[start(route,name),*shots]+([NEAR]if route=='rescue'else []),sha=r.sha(data))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),route,name,
                           module='tools.larkspur_rescue_run')


def cases():
    for route in (*ROLES,*NATURAL):
        for name in NAMES if route=='rescue'else ('stock',):
            yield route,name


def record(folder,cart,en=True,*,selected=None):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/k/w,cart,k,w,en)for k,w in (selected or cases())]
        for job in jobs:
            job.result()


def paired(root,base,trial,*,selected=None):
    record(root/'control',base,False,selected=selected)
    record(root/'trial',trial,selected=selected)


if __name__=='__main__':
    worker(*sys.argv[1:])
