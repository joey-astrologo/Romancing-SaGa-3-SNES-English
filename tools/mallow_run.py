"""Assisted throne visits with alternate timing and button choices."""
import ctypes
import json
from concurrent.futures import ThreadPoolExecutor
from . import mallow as m
from .remaster import check

t=m.prior.t
ROOT=m.ROOT/'final'
SEAT=t.SEAT
STORIES={'awe':0x909,'prayer':0x90a,'work':0x90b,'rest':0x90b,'cancel':0x90b,'up':0x90b}
NAMES=('stock','Mikhail','I','Li','Luna','WWWWWWWW')


def schedule(story,gap=183):
    check(story in STORIES and gap>=140,'Unknown throne path')
    first=136521
    advances=[first]
    action={}
    shots=[first-25]
    if story=='prayer':
        advances.extend((first+gap,first+2*gap))
        shots.extend([first+gap-25,first+2*gap-25])
    if story in ('rest','up'):
        action[first-40]=5
        if story=='up':
            action[first-20]=4
            shots=[first-60,first-28,first-5]
        else:
            shots.insert(0,first-60)
    for n in advances:
        action[n]=0 if story=='cancel'else 8
    size=advances[-1]+(310 if story in ('work','up')else 190)
    tape=bytearray(t.route('yes')[0][:136371]+bytes([255])*(size-136371))
    for n,key in action.items():
        tape[n:n+3]=bytes([key])*3
    return bytes(tape),shots,advances


def worker(digest,path,settings,story,name):
    key=STORIES[story]
    def prepare(tick,ptr):
        if tick!=SEAT:
            return
        check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong branch')
        ctypes.memmove(ptr+0xf484,m.h(t.REDIRECT[key]),2)
        if name!='stock':
            check(key==0x909 and name in NAMES,'Wrong actor')
            ctypes.memmove(ptr+0xf000,b'\x05',1)
            ctypes.memmove(ptr+0xf300,m.prior.q.assist.encoded(5,name),8)
    t.t.walk.worker(digest,path,settings,before_sample=prepare)


def capture(folder,cart,story,gap=183,name='stock'):
    tape,shots,advances=schedule(story,gap)
    state=m.p.ROOT/f'sit/s{SEAT}.bin'
    check(m.r.sha(state.read_bytes())==m.prior.STATES['yes'],'Changed throne approach')
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    opts=dict(lo=SEAT,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=shots+advances+[136325],sha=m.r.sha(tape))
    t.t.walk.road.g.h._capture(folder,cart,m.r.sha(cart),str(path.resolve()),json.dumps(opts),story,name,
                               module='tools.mallow_run')


def basic(root):
    cart=m.build(m.parent())
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/story,cart,story)for story in STORIES]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


SHA='fcd725760c9dd86165592111c8675129e68c3b056feb30e805d883859783fd8c'


def cases():
    for story in STORIES:
        yield story,183,'stock'
    for name in NAMES[1:]:
        yield 'awe',183,name
    for gap in (140,250):
        yield 'prayer',gap,'stock'


def record(root=ROOT):
    base=m.parent()
    trial=m.build(base)
    check(m.r.sha(trial)==SHA,'Wrong Mallow')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as f:
        f.write(trial)
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(m.s.orders.proof.k.u.pub.p.probes,root,trial)]
        for side,cart in [('control',base),('trial',trial)]:
            for story,gap,name in cases():
                jobs.append(pool.submit(capture,root/side/story/str(gap)/name,cart,story,gap,name))
        for job in jobs:
            job.result()


def earlier(root=ROOT):
    trial=(root/'test.sfc').read_bytes()
    check(m.r.sha(trial)==SHA,'Wrong Mallow')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(t.assisted,root/'older/throne'/str(key),trial,key)for key in range(8)]
        for mode in t.t.ROUTES:
            tape,shots,ram=t.route(mode)
            jobs.append(pool.submit(t.t.walk.capture,root/'older'/mode,trial,tape,shots,
                                    checkpoints=[t.t.START,SEAT+(300 if mode=='later'else 0)],ram=ram+shots))
        for job in jobs:
            job.result()
