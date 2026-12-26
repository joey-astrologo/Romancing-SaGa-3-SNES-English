"""Snes9x visits to the weapon and armor proposals, including the unassigned state."""
import ctypes
import json
import sys
from typing import NamedTuple
from concurrent.futures import ThreadPoolExecutor
from . import gardenia_run as t
from .remaster import check

ROOT=t.r.WORK/'hibiscus/development'
SERIES={
    'weapon':(0x3b,0x17,0x35,0x0c,0x1c,0x3c,0x49,0x21,0x2b,0x33,0x10,0x37,0x47,0x18,0x3d,0x20,0x4a,0x11),
    'armor':(0xb4,0xc5,0x64,0xa1,0xd9,0xb5,0x5d,0xcb,0x95,0xbb,0xb6,0xaf,0x54,0x5a,0x65,0xc6,0xa6,
             0x96,0x63,0xcc,0x56,0x6a,0xa3),
}


class Case(NamedTuple):
    kind:str
    index:int
    choice:int=0
    materials:bool=True


def flags(case):
    check(0<=case.index<=len(SERIES[case.kind]),'Wrong development step')
    area=bytearray(8)
    if case.materials:
        area[:2]=b'\xff\xff'
    first=0 if case.kind=='weapon'else 20
    for j in range(first,first+case.index):
        area[2+j//8]|=128>>(j%8)
    return bytes(area)


def worker(digest,path,settings,options):
    cfg=Case(*json.loads(options))
    def prepare(tick,ptr):
        if tick==t.SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
            ctypes.memmove(ptr+0xf484,b'\x0c\x00',2)
        if tick==136840:
            ctypes.memmove(ptr+0xf31c,(50000).to_bytes(4,'little'),4)
            data=flags(cfg)
            ctypes.memmove(ptr+0xf4da,data,len(data))
    t.t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def plan(case):
    steps=[(136990+i*16,5)for i in range(2 if case.kind=='weapon'else 3)]+[(137080,8)]
    if case.choice==1:
        steps.append((137350,5))
    steps.append((137390,8 if case.choice>=0 else 0))
    return t.schedule(0,steps=steps,end=138010),[136836,137065,137310,137380,137650]


def capture(folder,cart,case):
    check(t.r.sha(t.STATE.read_bytes())==t.t.m.prior.STATES['yes'],'Different throne checkpoint')
    tape,shots=plan(case)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as output:
        output.write(tape)
    opts=dict(lo=t.SEAT,state=str(t.STATE.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[t.SEAT,136325,136565,136625,*shots],sha=t.r.sha(tape))
    t.t.t.t.walk.road.g.h._capture(folder,cart,t.r.sha(cart),str(path.resolve()),json.dumps(opts),
                                  json.dumps(case),module='tools.hibiscus_development_run')


def batch(root,carts,cases):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/name,cart,case)for name,case in cases for side,cart in carts.items()]
        for task in jobs:
            task.result()


def cases():
    for k,items in SERIES.items():
        for i,item in enumerate(items):
            yield f'{k}-{item:02X}',Case(k,i)
        yield k+'-no',Case(k,0,1,False)
        yield k+'-back',Case(k,len(items)-1,-1)
        yield k+'-empty',Case(k,len(items),-1)
    yield 'missing-material',Case('weapon',17,-1,False)


if __name__=='__main__':
    worker(*sys.argv[1:])


def more():
    for kind,items in SERIES.items():
        yield kind+'-unassigned',Case(kind,len(items))
    yield 'unassigned-material',Case('weapon',17,0,False)
    yield 'weapon-skip',Case('weapon',2,0,False)
    yield 'armor-skip',Case('armor',1,0,False)


def replay(root=ROOT/'aligned'):
    from . import hibiscus_development as h,hibiscus_policy_run as p
    base=h.redbud.read()
    cart=h.build(base)
    check(t.r.sha(cart)==h.SHA,'Different development image')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(cart)
    batch(root,dict(control=base,trial=cart),[*cases(),*more()])
    p.markers(root,cart)
