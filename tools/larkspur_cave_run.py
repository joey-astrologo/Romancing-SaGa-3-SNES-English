"""Snes9x inputs from the confirmed Julian checkpoint on cave map 131."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import ctypes
import json
import sys
from . import larkspur_cave as s,larkspur_monika_run as u
from .remaster import check

r,q=s.r,u.q
walk=q.u.c.walk
START=140864
STATE=s.ROOT/'julian'/f's{START}.bin'
STATE_SHA='78521da1ba69838575dcf8c20b96f3edd2daa7f441992049c2ae3515593bd88d'
RAM_SHA='55abfab289f02dc17eb7477a8a4225399e8037a5b835664201c29a5aba2f0ebf'
STEPS='r50 u55 r32 u85 l52 u98 u40 r160 d155 r15 u54 r58 w130 r214 d142 r137 u8 w65'
TALK=142414
SHIFT=170
ROLES={'monika':{0xf482:0,0xf485:0xc0,0xf000:6},'both':{0xf485:0xa0}}
ROUTES=('exit','julian','monika','both','new','old','cancel')


move=lru_cache(maxsize=16)(q.u.move)


@lru_cache(maxsize=1)
def prefix_keys():
    return u.plan('julian',True)[0]


def approach(folder,cart):
    keys=prefix_keys()+bytes([255])*10
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(keys)
    opts=dict(lo=q.START,state=str(u.u.BASE.resolve()),shots=[len(keys)],checkpoints=[START],ram=[],sha=r.sha(keys))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),'lady','stock',
                           module='tools.larkspur_quarters_run')


@lru_cache(maxsize=16)
def plan(route,en=True):
    check(route in ROUTES,'Unknown cave visit')
    prefix=prefix_keys()
    check(len(prefix)==START,'Changed cave entry')
    if route=='exit':
        return prefix+move('l20 w126 a3 w85 r20 w40'),[START+120]
    moves=prefix+move(STEPS)
    check(len(moves)==TALK,'Wrong bard walk')
    both=route=='both'
    end=TALK+SHIFT*(2 if both else 5)
    keys=bytearray(moves+bytes([255])*(end-TALK))
    shots=[]
    tap=move('a3')
    for t in range(TALK,end,SHIFT):
        if en or both or t!=TALK+SHIFT*3:
            keys[t:t+3]=tap
            shots.append(t+SHIFT-35)
    if both:
        shots.insert(0,TALK+70)
    keys.extend(tap+bytes([255])*97)
    shots.append(end+80)
    if route=='cancel':
        keys.extend(bytes(3)+bytes([255])*43)
        shots.append(end+140)
    if route!='new':
        keys.extend(move('d3 w25'))
    if route not in ('old','new'):
        keys.extend(move('d3 w25'))
    if route!="new": shots.append(len(keys)-6)
    keys.extend(tap+bytes([255])*(105 if route not in ('old','new')else 31))
    return bytes(keys),shots


def setup(route):
    opts={k:bytes([v])for k,v in ROLES.get(route,{}).items()}
    if route=='monika':
        opts[0xf300]=q.names.encoded(6,'stock')
    return opts


def worker(digest,path,opts,route):
    def apply(tick,ptr):
        if tick==START:
            check(r.sha(ctypes.string_at(ptr,131072))==RAM_SHA,'Wrong cave state')
            for addr,raw in setup(route).items():
                ctypes.memmove(ptr+addr,raw,len(raw))
    walk.worker(digest,path,opts,before_sample=apply)


def capture(folder,cart,route,en=True):
    check(r.sha(STATE.read_bytes())==STATE_SHA,'Wrong cave checkpoint')
    data,shots=plan(route,en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=START,state=str(STATE.resolve()),shots=[*shots,len(data)],checkpoints=[],ram=[START,*shots],sha=r.sha(data))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),route,
                           module='tools.larkspur_cave_run')


def record(folder,cart,en=True,*,routes=ROUTES):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/route,cart,route,en)for route in routes]
        for future in jobs:
            future.result()


def paired(root,base,trial,*,routes=ROUTES):
    record(root/'control',base,False,routes=routes)
    record(root/'trial',trial,routes=routes)


if __name__=='__main__':
    worker(*sys.argv[1:])
