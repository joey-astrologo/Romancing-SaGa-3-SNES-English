"""Paired Loanne crisis checks with the throne checkpoint."""
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
import ctypes
import json
import sys
from . import hibiscus_advisors_run as old,verbena
from .remaster import check

t=old.t
ROOT=t.r.WORK/'hibiscus/threats'
FLAGS={'bune':{0xf4b0:0x20},'abyss':{0xf4b0:0x50,0xf4c3:8,0xf4bc:6},
       'mercenaries':{0xf4bc:0},'edwin':{0xf4bc:2},'bandits':{0xf4bc:4},
       'industry':{0xf4e7:0},'social':{0xf4e6:0}}


class Case(NamedTuple):
    name:str
    funds:int=100000
    force:bool=True
    key:int=8


def worker(digest,path,settings,options):
    case=Case(*json.loads(options))
    def prepare(tick,ptr):
        if tick==t.SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
            ctypes.memmove(ptr+0xf484,b'\x0c\x00',2)
            for address,value in FLAGS[case.name].items():
                ctypes.memmove(ptr+address,bytes([value]),1)
            if case.name not in ('industry','social'):
                ctypes.memmove(ptr+0xf31c,case.funds.to_bytes(4,'little'),4)
        if case.force and case.name in ('mercenaries','edwin','bandits')and tick==136341:
            value=ctypes.string_at(ptr+0xf4c2,1)[0]
            check(value>>4==15,'Unexpected 95A lottery result')
            ctypes.memmove(ptr+0xf4c2,bytes((value&15,)),1)
    t.t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def capture(folder,cart,case,tape,shots):
    check(t.r.sha(t.STATE.read_bytes())==t.t.m.prior.STATES['yes'],'Different throne checkpoint')
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as output:
        output.write(tape)
    opts=dict(lo=t.SEAT,state=str(t.STATE.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[t.SEAT,136325,136565,136625,*shots],sha=t.r.sha(tape))
    t.t.t.t.walk.road.g.h._capture(folder,cart,t.r.sha(cart),str(path.resolve()),json.dumps(opts),
                                  json.dumps(case),module='tools.hibiscus_threats_run')


if __name__=='__main__':
    worker(*sys.argv[1:])


NAMES=('mercenaries','edwin','bandits')
ANSWER={'mercenaries':138020,'edwin':137760,'bandits':137240,'abyss':137240}


def cases():
    for label in (*NAMES,'abyss'):
        for key in [8,5,0]:
            yield f'{label}-{key}',Case(label,key=key)
    for label in ('bune','social','industry'):
        yield label,Case(label)
    for label in NAMES:
        yield label+'-low',Case(label,funds=99999)
        yield label+'-unforced',Case(label,force=False)


def plan(case,english):
    label=case.name
    if label in ('industry','social'):
        return t.schedule(3,steps=[(137270,8)],end=137720),[136815,137150,137505]
    if case.funds<100000 or not case.force:
        return old.input_tape(136820,[]),[136690]
    if label=='bune':
        return old.input_tape(138010,[(136720+i*260,8)for i in range(4)]),[136630,136890,137150,137410,137850]
    answer=ANSWER[label]
    steps=[(i,8)for i in range(136720,answer,260)]
    shots=[i-90 for i in range(136720,answer+1,260)]
    if label=='bandits':
        shots.insert(0,136524)
        if english:
            steps.insert(0,(136570,8))
    if case.key==5:
        steps.append((answer-65,5))
    if case.key==0 and label in NAMES:
        steps.append((answer,0))
        shots.extend([answer-8,answer+165])
        answer+=240
    else:
        shots.append(answer-8)
    steps.append((answer,0 if case.key==0 and label=='abyss'else 8))
    shots.append(answer+350)
    return old.input_tape(answer+510,steps),shots


def batch(root,carts,tests):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/name,cart,case,*plan(case,side=='trial'))for name,case in tests
              for side,cart in carts.items()]
        for job in jobs:
            job.result()


PHASE=[136550,136629,136889]


def extras(root,carts):
    from . import hibiscus_policy_run
    case=Case('bandits')
    for side,image in carts.items():
        for tick in PHASE if side=='control'else [136550]:
            capture(root/'lights'/side/str(tick),image,case,plan(case,side=='trial')[0],[tick])
    hibiscus_policy_run.markers(root,carts['trial'])


def replay(root=ROOT/'paired'):
    from . import hibiscus_threats as m
    base=verbena.read()
    cart=m.build(base)
    check(t.r.sha(cart)==m.SHA,'Wrong crisis image')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(cart)
    carts=dict(control=base,trial=cart)
    batch(root,carts,cases())
    extras(root,carts)
    boundaries(root,carts)


def taps():
    for name,entry in [('social',136874),('industry',136875)]:
        for delta,duration in ((-1,1),(0,1),(9,1),(10,1),(0,13)):
            yield f'{name}-{delta}-{duration}',Case(name),entry+delta,duration
    yield 'bandits-wait',Case('bandits'),0,0


def tap_plan(case,at,length):
    if length:
        tape=bytearray(t.schedule(3,end=137191))
        tape[at:at+length]=bytes(length)
    else:
        tape=old.input_tape(136950,[])
    return bytes(tape),[136910 if length else 136630]


def boundaries(root,carts):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/'boundary'/side/name,cart,case,*tap_plan(case,at,n))
              for name,case,at,n in taps()for side,cart in carts.items()]
        for job in jobs:
            job.result()
