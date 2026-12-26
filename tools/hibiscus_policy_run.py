"""Matched council choices on the Quince trial with selectable balances and treaties."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
from . import gardenia_run as t,hibiscus_policy as h
from .remaster import check

ROOT=h.ROOT
FUNDS=50000000
BANDS=('social','industry','low','average','full')


class Case(NamedTuple):
    band:int
    funds:int=FUNDS
    target:int=0
    option:int=0
    flags:int=0
    tap:int=0
    length:int=1


def worker(digest,path,settings,options):
    cfg=Case(*json.loads(options))
    def prepare(tick,ptr):
        if tick==t.SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2) and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
            ctypes.memmove(ptr+0xf484,b'\x0c\x00',2)
        if tick==136840:
            ctypes.memmove(ptr+0xf31c,cfg.funds.to_bytes(4,'little'),4)
            if cfg.flags:
                at=(0xf4e5,0xf4e5,0xf4e3)[cfg.band-2]
                val=ctypes.string_at(ptr+at,1)[0]
                shift=0 if cfg.band==2 else 4
                ctypes.memmove(ptr+at,bytes([val|(cfg.flags<<shift)]),1)
    t.t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def plan(case):
    diplomacy=case.band>=2
    first=case.band-2 if diplomacy else case.band
    steps=[(136990+16*i,5)for i in range(first)]+[(137080,8)]
    shots=[136836,137065,137235]
    if diplomacy:
        steps.extend((137250+16*i,5)for i in range(max(case.target,0)))
        steps.append((137350,8 if case.target>=0 else 0))
        shots.extend([137335,137535])
    select=137550 if diplomacy else 137250
    steps.extend((select+16*i,5)for i in range(max(case.option,0)))
    steps.append((select+150,8 if case.option>=0 else 0))
    shots.extend([select+140,select+385])
    tape=t.schedule(2 if diplomacy else 1,steps=steps,end=select+610)
    if case.tap:
        tape=bytearray(tape[:137440])
        tape[137200:]=bytes([255])*(len(tape)-137200)
        tape[case.tap:case.tap+case.length]=bytes(case.length)
        tape=bytes(tape)
        shots=[136836,137065,137145,137230]
    return tape,shots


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
                                  json.dumps(case),module='tools.hibiscus_policy_run')


def batch(root,base,test,cases):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,case in cases:
            for side,image in (('control',base),('trial',test)):
                jobs.append(pool.submit(capture,root/side/name,image,case))
        for job in jobs:
            job.result()


def preview():
    batch(ROOT/'preview',h.parent(),(ROOT/'candidate.sfc').read_bytes(),
          [(BANDS[i],Case(i,target=2,option=2))for i in (2,0,4,3,1)])


if __name__=='__main__':
    worker(*sys.argv[1:])


def cases():
    for i in (2,3,4):
        band=BANDS[i]
        for j in range(3):
            yield f'{band}-pay{j}',Case(i,target=j,option=j)
        yield band+'-quit',Case(i,target=3,option=-1)
        yield band+'-back',Case(i,target=-1,option=-1)
        yield band+'-money-quit',Case(i,target=1,option=3)
        yield band+'-money-back',Case(i,target=1,option=-1)
        for flags in (1,2,4,7):
            yield f'{band}-hide{flags}',Case(i,flags=flags,option=-1 if flags==7 else 0)
        for level,cost in enumerate((100000,1000000,10000000)[i-2]*v for v in range(3)):
            yield f'{band}-amount{level}',Case(i,funds=cost,option=level)
    for i,band in enumerate(BANDS[:2]):
        for j in range(-1,6):
            yield f'{band}-row{j}',Case(i,option=j)
        yield band+'-zero',Case(i,funds=0)
    for j,amount in enumerate((150000,300000,600000,1200000)):
        yield f'social-cost{j}',Case(0,funds=amount,option=j+1)


def replay(root=ROOT/'paired'):
    base=h.parent()
    image=h.build(base)
    check(h.r.sha(image)==h.SHA,'Different policy trial')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(image)
    batch(root,base,image,cases())


def extra():
    for balance in (9994389,9994390,9994391):
        yield f'full-limit{balance}',Case(4,funds=balance)


def more():
    for i in (2,3,4):
        for mask in (3,5,6):
            yield f'{BANDS[i]}-hide{mask}',Case(i,flags=mask)
    for i in (0,1):
        for tick,n in ((137144,1),(137145,1),(137150,1),(137151,1),(137145,10)):
            yield f'{BANDS[i]}-tap{tick}-{n}',Case(i,tap=tick,length=n)


def markers(root,cart):
    from . import quince_run
    quince_run.probe(root/'bank',cart)
    quince_run.k.directory_trial.sweep(root,cart,[],direct=True)


def final(root=ROOT/'aligned',reuse=None):
    base=h.parent()
    image=h.build(base)
    check(h.r.sha(image)==h.SHA,'Different policy trial')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(image)
    if reuse is not None:
        import shutil
        shutil.copytree(reuse/'control',root/'control')
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,case in [*cases(),*extra(),*more()]:
            for side,cart in [('trial',image),('control',base)]:
                folder=root/side/name
                if side=='control'and reuse is not None and folder.exists():
                    continue
                jobs.append(pool.submit(capture,folder,cart,case))
        for job in jobs:
            job.result()
    markers(root,image)
