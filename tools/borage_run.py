"""Both acceptances, both guards, and focused name checks."""
import ctypes
import json
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from . import borage as b
from .remaster import check

t=b.prior.t
ROOT=b.ROOT/'paired'
SHA='3e0e0570e2eef01c9742204a37fe7983ac74176251396c9d0ee0cad8cac89f9a'
MOVES={0x44b:'u130 l70 d3 w24',0x44c:'u100 r40 w60'}
ROUTES=('yes','later')
START=135253
NAMES={0:b.prior.assist.NAMES,6:('stock','typed','I','Luna','WWWWWWWW')}


@lru_cache(None)
def route(mode,guard):
    check(mode in ROUTES and guard in MOVES,'Unknown guard route')
    keys=t.tape(mode,True)+b.s.orders.w.sisters.moves(('w300 'if mode=='later'else '')+MOVES[guard])
    return keys+b.s.orders.w.sisters.moves('a3 w175 a3 w160'),len(keys)+150


def worker(digest,path,settings,actor,name):
    actor=int(actor)
    def prepare(tick,ptr):
        if tick==START:
            check(ctypes.string_at(ptr+0xf000,1)==b'\0'and
                  ctypes.string_at(ptr+0xf300,8)==b.prior.assist.encoded(0,'stock'),'Not Julian')
            ctypes.memmove(ptr+0xf000,bytes([actor]),1)
            ctypes.memmove(ptr+0xf300,b.prior.assist.encoded(actor,name),8)
    t.walk.worker(digest,path,settings,before_sample=prepare)


def assisted(folder,cart,actor,name):
    tape,tick=route('yes',0x44b)
    state=ROOT/'control/yes/44B'/f's{START}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    opts=dict(lo=START,state=str(state.resolve()),shots=[tick,len(tape)],checkpoints=[],ram=[tick],sha=b.r.sha(tape))
    t.walk.road.g.h._capture(folder,cart,b.r.sha(cart),str(path.resolve()),json.dumps(opts),str(actor),name,
                            module='tools.borage_run')


def record(root=ROOT):
    base=b.parent()
    trial=b.build(base)
    check(b.r.sha(trial)==SHA,'Wrong Borage image')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as stream:
        stream.write(trial)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(b.s.orders.proof.k.u.pub.p.probes,root,trial)]
        for mode in ROUTES:
            for guard in MOVES:
                tape,tick=route(mode,guard)
                for d,cart in [('control',base),('trial',trial)]:
                    folder=root/d/mode/f'{guard:03X}'
                    jobs.append(pool.submit(t.walk.capture,folder,cart,tape,[tick],checkpoints=[START],ram=[tick]))
        for job in jobs:
            job.result()


def names():
    with ThreadPoolExecutor(4)as pool:
        base=b.parent()
        trial=b.build(base)
        jobs=[pool.submit(assisted,ROOT/'assisted'/d/str(actor)/name,cart,actor,name)
              for actor,names in NAMES.items()for name in names for d,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
