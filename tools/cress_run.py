"""Take both palace offers through the two kitchen conversations."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
from . import borage_check as prior
from .remaster import check

b=prior.b
r=b.r
walk=prior.t.t.walk
ROOT=r.WORK/'cress-kitchen'
FINAL=ROOT/'balanced'
PARENT=prior.SHA
START=prior.t.START
ROUTES=prior.t.ROUTES
WAY='d30 w120 d50 w120 l100 d150 r62 u40 w150 '
BOTH='r85 u57 w15 a3 w185 a3 w35 d55 l112 u55 w15 a3 w185 a3 w160'
NAMES=('stock','typed','I','W','Li','JulianA','Luna','WWWWWWWW')


def parent():
    base=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Borage image')
    return base


@lru_cache(None)
def route(mode):
    check(mode in ROUTES,'Unknown kitchen path')
    delay=300 if mode=='later'else 0
    tape=prior.t.t.tape(mode,True)+b.s.orders.w.sisters.moves(('w300 'if delay else '')+WAY+BOTH)
    return tape,[tick+delay for tick in (136382,136845)]


def record(root,cart):
    def capture(mode):
        tape,shots=route(mode)
        walk.capture(root/mode,cart,tape,shots,checkpoints=[START],ram=shots)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,ROUTES))


def assisted(folder,cart,actor,name):
    tape,shots=route('yes')
    state=prior.ROOT/f'trial/yes/44B/s{START}.bin'
    check(r.sha(state.read_bytes())==prior.STATES['yes'],'Wrong palace checkpoint')
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    opts=dict(lo=START,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots,sha=r.sha(tape))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),str(actor),name,
                          module='tools.borage_run')


SHA='fa5694032422c808ab2f971c014db940fa26418de66ba29efc5dbe4c65dc7131'


def cases():
    from . import cress
    for actor,default in enumerate(cress.NAMES):
        for name in dict.fromkeys(('stock',default,*NAMES[2:])):
            yield actor,name


def trial(root=FINAL):
    from . import cress
    base=parent()
    cart=cress.build(base)
    check(r.sha(cart)==SHA,'Wrong Cress')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as out:
        out.write(cart)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(record,root/'trial',cart),
              pool.submit(b.s.orders.proof.k.u.pub.p.probes,root,cart)]
        for job in jobs:
            job.result()


def names(root=FINAL):
    trial=(root/'test.sfc').read_bytes()
    check(r.sha(trial)==SHA,'Wrong Cress')
    base=parent()
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(assisted,root/'names'/d/str(i)/name,cart,i,name)
              for i,name in cases()for d,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


def earlier(root=FINAL):
    # Borage's two-name conversation, then Chicory's extra name cases.
    trial=(root/'test.sfc').read_bytes()
    check(r.sha(trial)==SHA,'Wrong Cress')
    a=b.prior.assist
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(prior.t.assisted,root/'earlier/guards'/str(actor)/name,trial,actor,name)
              for actor,names in prior.t.NAMES.items()for name in names]
        jobs.extend(pool.submit(a.capture,root/'earlier/palace',trial,role,name,True)
                    for role,name in a.cases())
        for job in jobs:
            job.result()


def all_runs():
    with ThreadPoolExecutor(2)as pool:
        runs=[pool.submit(record,FINAL/'control',parent()),pool.submit(trial)]
        for job in runs:
            job.result()
    earlier()
    names()
