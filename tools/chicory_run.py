"""Controller-only paths through Julian's palace decision."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from . import savory_run as prev
from .remaster import check

s=prev.s.s
walk=prev.walk
ROOT=s.r.WORK/'chicory-palace'
FINAL=ROOT/'paired'
PARENT=prev.SHA
START=132631
ROUTES=('yes','later','no')


def parent():
    cart=(prev.ROOT/'test.sfc').read_bytes()
    check(s.r.sha(cart)==PARENT,'Unexpected Savory')
    return cart


@lru_cache(None)
def tape(mode,trial):
    check(mode in ROUTES,'Unknown decision')
    keys=bytearray(s.orders.w.pub()[:135253])
    if mode=='yes':
        keys[134550:134553]=bytes([255])*3
        keys[134603:]=bytes([255])*(len(keys)-134603)
    elif mode=='later':
        keys[134850:134853]=bytes([255])*3
    if trial:
        keys[134375:134378]=bytes([8])*3
    return bytes(keys)


def points(mode,trial):
    return [133215,133820,133970,134120,134270,*( [134360] if trial else [] ),134420,134580,
            *([]if mode=='yes'else[134730,134880])]


def record(root,cart,trial):
    def capture(mode):
        points_here=points(mode,trial)
        walk.capture(root/mode,cart,tape(mode,trial),points_here,checkpoints=[START],
                     ram=[*points_here,134600,*([134900]if mode!='yes'else[])])
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(capture,ROUTES))


SHA='88415474e8ef349580fb4d00e2f2ab9b4305bd24ede075905e14e835d3bfe69d'


def trial(root=FINAL):
    from . import chicory
    cart=chicory.build(parent())
    check(s.r.sha(cart)==SHA,'Unexpected Chicory')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as stream:
        stream.write(cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(record,root/'trial',cart,True),
              pool.submit(s.orders.proof.k.u.pub.p.probes,root,cart)]
        for job in jobs:
            job.result()
