"""Loanne crossroads from the original turn checkpoints for Khalid and Thomas."""
from functools import lru_cache
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_cross as s,larkspur_lance_run as l,larkspur_table_run as t
from .remaster import check

b,r,ROOT=s.b,s.r,s.ROOT
COMMANDS={'khalid':'d65 l67 u22 r16','thomas':'u69 r19 u34','accept':'u40 l13 w3',
          'decline':'u40 l13 w3','cancel':'u40 l13 w3'}
NATURAL={'khalid':'stock','thomas':'Luna','accept':'Luna','decline':'Luna','cancel':'Luna'}
PAGES={'khalid':7,'thomas':10,'accept':6,'decline':4,'cancel':4}


@lru_cache(maxsize=5)
def plan(route):
    khalid=route=='khalid'
    state,lo=(l.STATE,l.START)if khalid else(t.STATE,t.START)
    keys=bytearray(bytes([255])*lo if khalid else t.APPROACH[:lo])
    keys.extend(t.sis.moves(COMMANDS[route]))
    tick=len(keys)
    presses=[tick+160*i for i in range(1,PAGES[route]+1)]
    keys.extend(bytes([255])*(presses[-1]+310-tick))
    for time in [tick,*presses]:
        keys[time:time+3]=t.sis.moves('a3')
    shots=[ti-22 for ti in presses]
    if route in ('decline','cancel'):
        if route=='cancel':
            keys[presses[1]+54:presses[1]+57]=bytes(3)
            shots.insert(2,presses[1]+80)
        keys[presses[1]+91:presses[1]+94]=t.sis.moves('d3')
    return state,lo,bytes(keys),tuple(shots)


def worker(digest,path,settings,route,name):
    lo=json.loads(settings)['lo']
    def setup(tick,ptr):
        if tick==lo:
            actor=4 if route=='khalid'else 3
            check(ctypes.string_at(ptr+0xf300,8)==t.names.encoded(actor,NATURAL[route]),'Wrong speaker')
            if name!=NATURAL[route]:
                ctypes.memmove(ptr+0xf300,t.names.encoded(actor,name),8)
    t.t.walk.worker(digest,path,settings,before_sample=setup)


def capture(folder,cart,route,name):
    state,lo,data,shots=plan(route)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=lo,state=str(state.resolve()),shots=[*shots,len(data)],checkpoints=[],ram=[lo,*shots],sha=r.sha(data))
    t.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),route,name,
                              module='tools.larkspur_cross_run')


def cases(only_natural=False):
    for route in COMMANDS:
        names=(NATURAL[route],)if only_natural or route=='cancel'else ('stock','Khalid'if route=='khalid'else'Thomas','Luna','I','WWWWWWWW')
        for name in names:
            yield route,name


def record(folder,cart,*,only_natural=False):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/route/name,cart,route,name)for route,name in cases(only_natural)]
        for future in jobs:
            future.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


def paired(root,base,trial):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/route/name,cart,route,name)
              for route,name in cases()for side,cart in [('control',base),('trial',trial)]]
        for future in jobs:
            future.result()
