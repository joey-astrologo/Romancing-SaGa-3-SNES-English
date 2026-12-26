"""Paired Loanne development completion checks with the throne checkpoint."""
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
import ctypes
import json
import sys
from . import hibiscus_advisors_run as old,marigold
from .remaster import check

t=old.t
ROOT=t.r.WORK/'hibiscus/products'


class Case(NamedTuple):
    weapon:int=255
    armor:int=255
    wait:int=0


def worker(digest,path,settings,options):
    case=Case(*json.loads(options))
    def prepare(tick,ptr):
        if tick==t.SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
            ctypes.memmove(ptr+0xf484,b'\x0c\x00',2)
            ctypes.memmove(ptr+0xf4cc,bytes(case),3)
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
                                  json.dumps(case),module='tools.hibiscus_products_run')


if __name__=='__main__':
    worker(*sys.argv[1:])


def active(case):
    return [(kind,item)for kind,item,timer in [('weapon',case.weapon,case.wait>>4),('armor',case.armor,case.wait&15)]
            if item!=255 and not timer]


def cases():
    from .hibiscus_development_run import SERIES
    for group,items in SERIES.items():
        for item in items:
            yield f'{group}-{item:02X}',Case(**{group:item})
    yield 'first',Case(0x3b,0xb4)
    yield 'last',Case(0x11,0xa3)
    yield 'unassigned',Case(5,4)
    yield 'fallback',Case(8,9)
    yield 'none',Case()
    yield 'blocked',Case(0x3b,0xb4,0xff)
    yield 'weapon-pending',Case(0x11,0xa3,0x10)
    yield 'armor-pending',Case(0x11,0xa3,0x01)


def plan(case):
    n=len(active(case))
    end=(136990,137310,137650)[n]
    presses=[(136521,8),(136900,8),(137240,8)]
    return old.input_tape(end,presses[:n+1]),[136475,*[136835,137175][:n]]


def record(root,carts,visits):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/name,cart,case,*plan(case))for name,case in visits
              for side,cart in carts.items()]
        for job in jobs:
            job.result()


def replay(root):
    from . import hibiscus_products as h,hibiscus_policy_run,hibiscus_development_check as dev
    base=marigold.read()
    cart=h.build(base)
    check(h.r.sha(cart)==h.SHA,'Different completion image')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    record(root,dict(control=base,trial=cart),cases())
    taps(root,dict(control=base,trial=cart))
    hibiscus_policy_run.markers(root,cart)
    dev.capture(root/'development',cart)


def boundaries():
    for start,duration in [(136569,1),(136570,1),(136571,1),(136572,1),(136598,1),(136599,1),(136600,1),(136601,1),(136570,36),(136600,12)]:
        tape=bytearray(old.input_tape(136925,[(136521,8)]))
        tape[start:start+duration]=bytes([8])*duration
        yield f'{start}-{duration}',Case(armor=0x6a),bytes(tape),[136790]


def taps(root,carts):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/'boundary'/side/name,cart,case,tape,shots)
              for name,case,tape,shots in boundaries()for side,cart in carts.items()]
        for job in jobs:
            job.result()
