"""Julian from power-on, alternate speakers and redirections at the throne."""
import ctypes
import json
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from . import salsify as p
from .remaster import check

t=p.c.run
ROOT=p.ROOT/'paired'
PARENT=p.PARENT
SHA='a0d7cf183da7a938871ebc8ed76d202a9eff2895d1b3418c60e61c26a8191bb5'
SEAT=136300
WALK='d30 w120 d50 w120 l210 w90 d16 r32 u50 w160 u240 '
SAMPLE=(136370,136450,136625)
STEPS=(136325,136432,136438,136455,136645,136652)
REDIRECT={0x909:'000c',0x90a:'00c0',0x90b:'0c00'}


@lru_cache(None)
def route(mode):
    check(mode in t.ROUTES,'Unknown throne approach')
    delay=300 if mode=='later'else 0
    keys=t.prior.t.t.tape(mode,True)+t.b.s.orders.w.sisters.moves(('w300 'if delay else '')+WALK+'w60 a3 w210 a3 w180')
    return keys,[n+delay for n in SAMPLE],[n+delay for n in STEPS]


def worker(digest,path,settings,key):
    key=int(key)
    def prepare(tick,ptr):
        if tick!=SEAT:
            return
        check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf4be,1)==b'\x00','Wrong throne flags')
        if key in REDIRECT:
            ctypes.memmove(ptr+0xf484,p.h(REDIRECT[key]),2)
        else:
            check(0<=key<8,'Unknown voice')
            ctypes.memmove(ptr+0xf4be,bytes([key]),1)
    t.walk.worker(digest,path,settings,before_sample=prepare)


def assisted(folder,cart,key):
    tape,shots,ram=route('yes')
    if key in REDIRECT:
        tape=tape[:136430]
        shots=[]
        ram=[136325,136360]
    state=p.ROOT/f'sit/s{SEAT}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    opts=dict(lo=SEAT,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=ram+shots,sha=p.r.sha(tape))
    t.walk.road.g.h._capture(folder,cart,p.r.sha(cart),str(path.resolve()),json.dumps(opts),str(key),
                            module='tools.salsify_run')


def captures(root,base,trial):
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(assisted,root/d/f'{key:X}',cart,key)for key in (*range(8),*REDIRECT)
              for d,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


def record(root=ROOT):
    base=p.parent()
    cart=p.build(base)
    check(p.r.sha(cart)==SHA,'Wrong Salsify')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as out:
        out.write(cart)
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(p.s.orders.proof.k.u.pub.p.probes,root,cart)]
        for mode in t.ROUTES:
            tape,shots,ram=route(mode)
            for side,image in [('control',base),('trial',cart)]:
                jobs.append(pool.submit(t.walk.capture,root/side/mode,image,tape,shots,
                                        checkpoints=[t.START,SEAT+(300 if mode=='later'else 0)],ram=shots+ram))
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


def pub_cases():
    from . import chervil_julian_check as julian
    for who,harness in [('ellen',julian.e),('julian',julian)]:
        for mode in ('slow',*julian.e.EDITS):
            yield who,harness,mode


def pub_record(root=ROOT,*,control=None):
    from . import cumin_thomas_run as thomas
    def record_case(who,harness,mode,tag,cart):
        state=p.r.WORK/'cumin'/who/'trial/walk/turn.bin'
        harness.pub.h._capture(root/'pub'/tag/who/mode,cart,p.r.sha(cart),'trial',mode,str(state.resolve()),
                              module=harness.__name__)
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for tag,cart in [('control',p.parent() if control is None else control),('trial',(root/'test.sfc').read_bytes())]:
            for who,harness,mode in pub_cases():
                jobs.append(pool.submit(record_case,who,harness,mode,tag,cart))
            for name in ('stock','Luna','WWWWWWWW'):
                jobs.append(pool.submit(thomas.capture,root/'pub'/tag/'thomas'/name,cart,name))
        for job in jobs:
            job.result()
