"""Paired assisted replays of 90B from the existing Julian checkpoint."""
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
import ctypes
import json
import sys
from . import gardenia as g,mallow_run as t
from .remaster import check

r=g.r
SEAT=t.SEAT
STATE=t.m.p.ROOT/'sit/s136300.bin'
START=136730
ASSIST={'none':{},'money':{0xf31c:(50000).to_bytes(4,'little')},
        'castle':{0xf31c:(50000).to_bytes(4,'little'),0xf4c3:b'\x04',0xf4cf:b'\x10'},
        'full1':{0xf4e6:b'\xff'},
        'full2':{0xf4e7:b'\xff'},'both':{0xf4e6:b'\xff\xff'}}


def schedule(row,*,steps=(),end=137550):
    tape=bytearray(t.schedule('work')[0][:START]+b'\xff'*(end-START))
    for i in range(row%6):
        tape[START+20*i:START+20*i+3]=b'\x05'*3
    tape[136850:136853]=bytes([0 if row==6 else 8])*3
    for tick,key in steps:
        check(tick>=136900 and tick+3<end,'Input off tape')
        tape[tick:tick+3]=bytes([key])*3
    return bytes(tape)


def worker(digest,path,settings,mode):
    def prepare(tick,ptr):
        if 0xf31c in ASSIST[mode] and tick==136840:
            for at,data in ASSIST[mode].items():
                ctypes.memmove(ptr+at,data,len(data))
        if tick!=SEAT:
            return
        check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
        ctypes.memmove(ptr+0xf484,g.h(t.t.REDIRECT[0x90b]),2)
        if 0xf31c in ASSIST[mode]:
            return
        for at,data in ASSIST[mode].items():
            ctypes.memmove(ptr+at,data,len(data))
    t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def capture(folder,cart,tape,shots,mode='none',*,probes=(),state=STATE):
    check(r.sha(state.read_bytes())==t.m.prior.STATES['yes'],'Wrong checkpoint')
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as output:
        output.write(tape)
    opts=dict(lo=SEAT,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[SEAT,136325,*shots,*TRANSIENT,*probes],sha=r.sha(tape))
    t.t.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),mode,
                                module='tools.gardenia_run')


ROOT=g.ROOT/'paired'
# Mercenaries uses two additional cells. Record the row counter and
# interpreter status around the handoff to each following script.
TRANSIENT=(136879,136880,136897,136898,136914,136915,136931,136932)


class Case(NamedTuple):
    row:int
    mode:str='none'
    choice:int=-1
    early:int=0


def cases():
    for i,key in enumerate(('military','domestic','diplomacy','taxes','help','quit','back')):
        yield key,Case(i)
    for mode in ('full1','full2','both'):
        yield mode,Case(1,mode)
    for mode in ('money','castle'):
        yield mode,Case(0,mode)
        for option in range(6):
            yield f'{mode}-{option}',Case(0,mode,option)
    for i,key in enumerate(('domestic','diplomacy','taxes'),1):
        for option in range(4):
            yield f'{key}-{option}',Case(i,'none',option)
    for mode,opening in (('none',136908),('money',136949),('castle',136954)):
        yield f'{mode}-early',Case(0,mode,-1,opening)


def plan(case):
    row,mode,option,early=case
    shots=[136836]
    if row in (5,6):
        return schedule(row,end=137020),shots
    if early:
        return schedule(row,steps=[(early,0),(137300,0)]),shots+[137245]
    if option>=0:
        steps=[(136990+i*16,5)for i in range(option)]+[(137080,8)]
        return schedule(row,steps=steps,end=137510),shots+[137075]
    return schedule(row,steps=[(137020,0),(137300,0)]),shots+[136995,137245]


EARLY={
    'none-early':(136916,136917,136918,136919,136920,136921,136926,136927),
    'castle-early':(136962,136963,136968,136969),
}


def details(root,control,trial):
    with ThreadPoolExecutor(2)as pool:
        tasks=[]
        for name,probes in EARLY.items():
            case=dict(cases())[name]
            tape,shots=plan(case)
            for side,cart in (('control',control),('trial',trial)):
                tasks.append(pool.submit(capture,root/'early-ram'/side/name,cart,tape,shots,case.mode,probes=probes))
        for task in tasks:
            task.result()


def replay(root,control,trial):
    check(g.build(control)==trial and r.sha(trial)==g.SHA,'Wrong Gardenia')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as f:
        f.write(trial)
    with ThreadPoolExecutor(2)as pool:
        tasks=[]
        for side,cart in (('control',control),('trial',trial)):
            (root/side).mkdir()
            tasks.append(pool.submit(g.engine.probes,root/side,cart))
        for name,case in cases():
            tape,shots=plan(case)
            for side,cart in (('control',control),('trial',trial)):
                tasks.append(pool.submit(capture,root/side/name,cart,tape,shots,case.mode))
        for task in tasks:
            task.result()
    details(root,control,trial)


if __name__=='__main__':
    worker(*sys.argv[1:])
