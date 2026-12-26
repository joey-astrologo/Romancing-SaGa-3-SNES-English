"""Two cold recordings per build, plus separate edited-name and prior-departure cases."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import savory as s
from .remaster import check

t=s.previous
walk=t.walk
ROOT=s.ROOT/'paired'
SHA='23397c46d32b20d5f46169441dbb107134dd88b7ec3a85b9ae6a45575d347327'
START=t.THOMAS
COMMON=(170,370,570,770,1350,1480,1560)
REFUSE=(1770,2170,2370,2570,2829,2849,2871,2892,2912,2970,3170,3570,3770,3970,4170,4370,4570,4770)
ALLOW=(1770,1970,2170,2370)
NAMES=('stock','typed','Luna','I','W','Li','EllenA','WWWWWWWW')


def schedule(choice):
    tape=bytearray(t.approach()+t.ending(True))
    if choice:
        tape[START+1510:START+1513]=bytes([5])*3
        tape=tape[:START+2800]
    return bytes(tape)


def points(choice):
    shots=[START+n for n in COMMON+(ALLOW if choice else REFUSE)]
    if not choice:
        shots.extend(t.shots(len(t.approach()),True)[5:])
    return shots


def snapshots(choice):
    return [START+i for i in range(0,2600 if choice else 5200,200)]+[START+1510,START+1560,START+2440 if choice else START+4880]


def capture(root,cart,choice):
    folder=root/('allow'if choice else 'refuse')
    walk.capture(folder,cart,schedule(choice),points(choice),checkpoints=[START],ram=snapshots(choice))


def record(root=ROOT):
    base=s.parent()
    trial=s.build(base)
    check(s.r.sha(trial)==SHA,'Wrong Savory')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(capture,root/d,cart,c)for d,cart in [('control',base),('trial',trial)]for c in (0,1)]
        jobs.append(pool.submit(t.l.previous.orders.proof.k.u.pub.p.probes,root,trial))
        for job in jobs:
            job.result()


def name_bytes(name):
    return t.l.previous.actor_name(5,name)


def worker(digest,path,config,name,mode):
    import ctypes
    from unittest.mock import patch
    lib=walk.road.a.library()
    restore=lib.retro_unserialize
    def load(data,size):
        ok=restore(data,size)
        check(ok,'Invalid table state')
        ptr=lib.retro_get_memory_data(2)
        check(ctypes.string_at(ptr+0xf482,3)==s.h('2c1110')and
              ctypes.string_at(ptr+0xf300,8)==name_bytes('Luna')and
              ctypes.string_at(ptr+0xf000,1)==b'\1','Wrong initial party')
        ctypes.memmove(ptr+0xf300,name_bytes(name),8)
        if mode=='away':
            ctypes.memmove(ptr+0xf483,b'\1',1)
        return ok
    with patch.object(lib,'retro_unserialize',load),patch.object(walk.road.a,'library',return_value=lib):
        walk.worker(digest,path,config)


def local(mode):
    if mode=='away':
        tape=schedule(0)[:START]+t.sis.moves('a3 w197 '*8+'w300')
        ticks=(170,370,570,770,970,1170,1370)
    else:
        yes=mode=='allow'
        tape=schedule(yes)[:START+(2800 if yes else 5200)]
        ticks=(170,1560,1770,2370)if yes else (170,1560,2970,3970,4770)
    return tape,[START+i for i in ticks]+[len(tape)]


def cases():
    for name in NAMES:
        for mode in ('allow','refuse'):
            yield name,mode
    for name in ('stock','Luna'):
        yield name,'away'


def assist(folder,cart,name,mode):
    dest=folder/mode/name
    tape,shots=local(mode)
    path=dest.with_suffix('.keys')
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=START,state=str((t.ROOT/'trial'/f's{START}.bin').resolve()),shots=shots,
              checkpoints=[],ram=[START,*shots[:-1]],sha=s.r.sha(tape))
    walk.road.g.h._capture(dest,cart,s.r.sha(cart),str(path.resolve()),json.dumps(opts),name,mode,
                           module='tools.savory_run')


def assisted(root=ROOT/'names',cases_to_run=None):
    base=s.parent()
    trial=s.build(base)
    check(s.r.sha(trial)==SHA,'Wrong Savory')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(assist,root/d,cart,*case)for case in (cases_to_run or cases())
              for d,cart in (('control',base),('trial',trial))]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
