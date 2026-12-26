"""Reproduce Military from the throne seat. Assist flags only before the selection."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
from . import gardenia_run as t
from .remaster import check

ROOT=t.r.WORK/'hibiscus/military'


class Case(NamedTuple):
    row:int=1
    rank:int=0
    flags:str='00000000'
    choice:int=0
    tick:int=137450
    funds:int=50000
    short:bool=False


def worker(digest,path,settings,options):
    cfg=Case(*json.loads(options))
    def prepare(tick,ptr):
        if tick==t.SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2) and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
            ctypes.memmove(ptr+0xf484,b'\x0c\x00',2)
        if tick==136840:
            if cfg.row==3:
                for at,data in t.ASSIST['castle'].items():
                    ctypes.memmove(ptr+at,data,len(data))
            ctypes.memmove(ptr+0xf31c,cfg.funds.to_bytes(4,'little'),4)
            if cfg.row==1:
                flags=bytes.fromhex(cfg.flags)
                check(len(flags)==4 and not ctypes.string_at(ptr+0xf4d7,1)[0],'Wrong initial research')
                ctypes.memmove(ptr+0xf4d7,bytes([cfg.rank<<4]),1)
                ctypes.memmove(ptr+0xfae1,flags[:3],3)
                ctypes.memmove(ptr+0xfaea,flags[3:],1)
        if cfg.short and tick==137360:
            ctypes.memmove(ptr+0xf31c,(49999).to_bytes(4,'little'),4)
    t.t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def plan(case):
    steps=[(136990+i*16,5)for i in range(case.row)]+[(137080,8)]
    if case.choice==1:
        steps.append((137380,5))
    steps.append((case.tick,8 if case.choice>=0 else 0))
    shots=[136836,137065,137310,137415,*([137500]if case.short else []),137725]
    if case.row==1 and case.choice==0 and not case.short:
        steps.append((137780,8))
    return t.schedule(0,steps=steps,end=138100),shots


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
                                  json.dumps(case),module='tools.hibiscus_military_run')


def batch(root,carts,cases):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/name,cart,case)for name,case in cases for side,cart in carts.items()]
        for task in jobs:
            task.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


# Rank, initial known formation/tactic bits and newly granted bit in E1,E2,E3,EA.
AWARDS={
    0x922:(0,'00000000','00000008'),0x923:(0,'00000008','00000001'),
    0x920:(0,'00000009','00000004'),0x921:(0,'0000000d','00000002'),
    0x927:(1,'00000000','00200000'),0x925:(1,'00200000','00100000'),0x926:(1,'00300000','00008000'),
    0x92b:(5,'00000000','00010000'),0x929:(5,'00010000','00004000'),0x92a:(5,'00014000','00080000'),
    0x92f:(9,'00000000','80000000'),0x92d:(9,'80000000','00040000'),0x92e:(9,'80040000','00002000'),
}


def cases():
    for n,(rank,flags,_) in AWARDS.items():
        yield f'award{n:X}',Case(rank=rank,flags=flags)
    for row,label in ((0,'hire'),(1,'study'),(3,'deploy')):
        for op,suffix in ((-1,'back'),(1,'no'),(0,'yes')):
            if op==0 and row==1:
                continue
            yield label+'-'+suffix,Case(row=row,choice=op)
        yield label+'-short',Case(row=row,short=True)


def replay(root=ROOT/'final'):
    from . import hibiscus_military as army,hibiscus_policy_run as old
    base=army.parent()
    cart=army.build(base)
    check(t.r.sha(cart)==army.SHA,'Wrong Military image')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(cart)
    batch(root,dict(control=base,trial=cart),cases())
    old.markers(root,cart)
