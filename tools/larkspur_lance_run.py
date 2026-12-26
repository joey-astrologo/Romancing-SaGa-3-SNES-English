"""Turn left to visit Sarah before Ellen on Khalid’s existing Cumin walk."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_lance as s,cumin_walk_sisters as sis,chicory_assist as names
from .remaster import check

b,r,ROOT=s.b,s.r,s.ROOT
STATE=r.WORK/'cumin/ellen/trial/walk/turn.bin'
START=76994
NAMES=('stock','Khalid','Luna','I','WWWWWWWW')
ROUTES=('accept','decline','cancel')
# Only the suffix from the saved state is consumed.
APPROACH=bytes([255])*START+sis.moves('d68 l61 u59 r27 w10')
PRESSES=(77363,77513,77695,77845,77995,78145,78295,78445,78595)


def inputs(route,en):
    check(route in ROUTES and len(APPROACH)==77219,'Wrong pub path')
    accept=route=='accept'
    keys=bytearray(APPROACH)
    keys.extend(bytes([255])*((78900 if accept else 78000)-len(keys)))
    keys[77219:77222]=sis.moves('a3')
    if route=='decline':
        keys[77600:77603]=sis.moves('d3')
    shots=[]
    for i,t in enumerate(PRESSES):
        if not accept and i>3 or accept and i==7 and not en:
            continue
        keys[t:t+3]=sis.moves('b3'if i==2 and route=='cancel'else'a3')
        shots.append(t-25)
    if route=='cancel':
        # The original 31 menu ignores B. Check that it stays open, then decline.
        keys[77732:77735]=sis.moves('d3')
        keys[77784:77787]=sis.moves('a3')
        keys[77845:77848]=bytes([255])*3
        keys[77899:77902]=sis.moves('a3')
        shots[-1:]=[77760,77875]
    return bytes(keys),shots


def worker(digest,path,settings,name):
    def preload(tick,ptr):
        if tick==START:
            check(ctypes.string_at(ptr+0xf300,8)==names.encoded(4,'stock'),'Expected Khalid')
            if name!='stock':
                ctypes.memmove(ptr+0xf300,names.encoded(4,name),8)
    sis.walk.worker(digest,path,settings,before_sample=preload)


def capture(folder,cart,route,name,en):
    check(r.sha(STATE.read_bytes())=='0704e8e7ac778e24782ce6683507f0cea6f0c29bd2da8cd92c5b39cff67b5812','Wrong Cumin checkpoint')
    data,shots=inputs(route,en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=START,state=str(STATE.resolve()),shots=[*shots,len(data)],checkpoints=[],
              ram=[START,*shots],sha=r.sha(data))
    sis.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),name,
                              module='tools.larkspur_lance_run')


def record(folder,cart,*,en=True,spelling=NAMES):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/name/route,cart,route,name,en)for name in spelling for route in ROUTES]
        for future in jobs:
            future.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


def paired(root,base,trial):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/name/route,cart,route,name,en)
              for name in NAMES for route in ROUTES for side,en,cart in [('control',False,base),('trial',True,trial)]]
        for future in jobs:
            future.result()
