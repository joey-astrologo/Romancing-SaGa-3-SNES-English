"""Controller-only voyage from Julian's cave and the attendant's shared farewell."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import ctypes
import json
import sys
from . import larkspur_guardian as s,larkspur_ship_run as ship,larkspur_return_run as old
from .remaster import check

r,move,walk=s.r,ship.move,ship.walk
WALK='d90 w140 l80 u160 w165 u42 r168 w123 d60 l152 d223 w75 u28 l62 u140 w125 u160 l16 u30 r50 a3 w108'
CABIN='d38 r83 w175 r20 u71 r99 a3 w114 d19 r15 u12 a3'
HOLD='w85 l18 u25 l142 w52 d20 r43 d125 w180 u17 l90 w180'
START=149180
DECK=153495
END=158536
TAPS=(149402,149952,154390,154580,154980,155160,155340,156760,157020,158310)


@lru_cache(maxsize=1)
def tape():
    path=old.plan('pair')[0]+move(WALK)
    check(len(path)==149295,'Changed visit')
    data=bytearray(path+bytes([255])*(END-len(path)))
    cabin=move(CABIN)
    check(DECK+len(cabin)==154147,'Wrong cabin time')
    data[DECK:DECK+len(cabin)]=cabin
    hold=move(HOLD)
    data[155343:155343+len(hold)]=hold
    for t in TAPS:
        data[t:t+3]=move('a3')
    return bytes(data)


def approach(root,cart):
    lo,state=old.start('pair','stock')
    walk.capture(root/'palace',cart,tape()[:START+10],state=state,checkpoints=[START])


def plan():
    return tape(),sorted([*[t-50 for t in TAPS],154695,153450,158470])


def capture(path,cart,state):
    keys,shots=plan()
    walk.capture(path,cart,keys,shots,state=state,ram=[START,*shots],checkpoints=[154098,158535])


NAMES=('typed','Luna','I','WWWWWWWW')
NAME_AT=154098
STATE='9f5f863d8593874de3ab4f5902929198055e70d7b449356cdd0079f20871ad5f'
ROOM=s.FINAL/'palace'/f's{START}.bin'
ENCODE=old.u.q.names.encoded


def named():
    return tape()[:155466],[154695,154930,155290]


def worker(digest,path,opts,name):
    def setup(t,ptr):
        if t==NAME_AT:
            check(ctypes.string_at(ptr+0xf300,8)==ENCODE(0,'stock')and
                  ctypes.string_at(ptr+0xf482,1)==b'\xc0','Different lead at the cabin')
            ctypes.memmove(ptr+0xf300,ENCODE(0,name),8)
    walk.worker(digest,path,opts,before_sample=setup)


def alternate(folder,cart,name):
    data,shots=named()
    path=folder.with_suffix('.keys')
    with path.open('xb')as out:
        out.write(data)
    state=folder.parent/'stock'/f's{NAME_AT}.bin'
    opts=dict(lo=NAME_AT,state=str(state.resolve()),shots=[*shots,len(data)],ram=shots,checkpoints=[],sha=r.sha(data))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),name,
                          module='tools.larkspur_guardian_run')


def monika(*,fast=False):
    data=ship.plan('stairs')[0]
    if fast:
        return data,[157694,157878,162444,163879]
    # In the former fast-forward tape the first press overlaps the last
    # words of the translated farewell. Use the next tap for both languages.
    check(data[159564:159567]==move('a3'),'Wrong farewell sample')
    return data[:159564]+move('w3')+data[159567:],[157694,159580,162444,163879]


def farewell(folder,cart,*,fast=False):
    data,shots=monika(fast=fast)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(data)
    prior=ship.prior
    opts=dict(lo=prior.START,state=str(prior.v.state('julian','stock').resolve()),shots=[*shots,len(data)],
              ram=shots,checkpoints=[],sha=r.sha(data))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),'monika','stock',
                           str(prior.choice_pc()),module='tools.larkspur_dark_run')


def record(folder,cart):
    check(r.sha(ROOM.read_bytes())==STATE,'Wrong palace checkpoint')
    with ThreadPoolExecutor(2)as pool:
        alt=pool.submit(farewell,folder/'farewell',cart)
        pool.submit(capture,folder/'stock',cart,ROOM).result()
        names=[pool.submit(alternate,folder/n,cart,n)for n in NAMES]
        alt.result()
        for job in names:job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
