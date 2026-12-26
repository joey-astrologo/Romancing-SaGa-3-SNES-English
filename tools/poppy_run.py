"""Clover and Poppy equipment interactions in the two rooms on map 25B."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
from . import poppy as p
from .remaster import check

t=p.prior.t
ROOT=p.ROOT/'final'
SHA='b9257e4d4526f2a62c8b59feae5cd9e9ba33c73046caaf26fcad077e1e16bddc'
JAR='d380 r56 u45 w180 l34 u85 l10 w16 '
SEEN='d415 w190 r104 u8 w16 '
PICKLE='d380 r56 u45 w180 l34 u85 r8 d16 l8 w20 '
BED={'right':('r16 u10 w20 ',0x405),'left':('l8 u10 w20 ',0x406),
     'shelf':('d24 l76 d180 l116 u205 l65 u68 r24 u20 w20 ',0x407)}
CHANGE=10144
LO=t.LO


def schedule(path,delay=0):
    observed=path=='seen'
    check(delay>=-40,'Too little reading time')
    moves=p.s.orders.w.sisters.moves
    if path in BED:
        first=t.approach()[:7700]+moves(BED[path][0])
    else:
        first=t.approach()+moves(t.STAIRS+({'seen':SEEN,'pickle':PICKLE}.get(path,JAR)))
    start=len(first)
    action={start:8}
    gap=130+delay
    shots=[]
    def advance(n,key=8,offset=12):
        shots.append(n-offset)
        action[n]=key
    n=start
    for _ in range(2):
        n+=gap
        advance(n)
    n+=gap
    advance(n)
    if path!='pickle':
        n+=gap
        if path in ('keep','up','repeat'):
            action[n-55]=5
            if path=='up':shots.append(n-39)
        if path=='up':
            action[n-28]=4
        advance(n,0 if path=='cancel'else 8,12 if path=='up' else 39)
        if path=='repeat':
            action[n+110]=8
            n+=110+gap
            action[n]=8  # Same prompt as the first visit. The capture harness requires distinct frames.
            n+=gap
            advance(n,offset=39)
        if path in ('retrieve','leave','back','up','repeat',*BED):
            action[n+110]=8
            n+=110+gap
            if path in ('leave','up'):
                action[n-55]=5
                if path=='up':shots.append(n-39)
            if path=='up':
                action[n-28]=4
            advance(n,0 if path=='back'else 8,12 if path=='up' else 39)
    tape=bytearray(first+bytes([255])*(n+120-start))
    for tick,key in action.items():
        tape[tick:tick+3]=bytes([key])*3
    tape[n+60:n+92]=bytes([6 if observed else 5])*32
    return bytes(tape),shots,sorted(action)


def worker(digest,path,settings,key):
    key=int(key)
    def redirect(tick,ptr):
        if tick==CHANGE:
            check(key in range(0x404,0x409)and ctypes.string_at(ptr+0xda92,3)==p.h('0403fe'),'Wrong jar')
            ctypes.memmove(ptr+0xda93,bytes([key%256]),1)
    t.walk.worker(digest,path,settings,before_sample=redirect)


def capture(folder,cart,path,delay=0,key=None,cold=False):
    tape,shots,actions=schedule(path,delay)
    state=p.prior.ROOT/'trial/loop/s8270.bin'
    check(p.r.sha(state.read_bytes())==t.STATE,'Wrong corridor')
    ram=[7700 if path in BED else CHANGE,*shots,*actions,*(n+24 for n in actions)]
    if key is None:
        t.walk.capture(folder,cart,tape,shots,state=None if cold else state,checkpoints=[7700 if path in BED else LO]if cold else [],ram=ram)
        return
    check(not cold,'No assisted power-on')
    button=folder.with_suffix('.keys')
    folder.parent.mkdir(parents=True,exist_ok=True)
    with button.open('xb')as f:
        f.write(tape)
    opts=dict(lo=LO,state=str(state.resolve()),shots=shots+[len(tape)],ram=ram,checkpoints=[],sha=p.r.sha(tape))
    t.walk.road.g.h._capture(folder,cart,p.r.sha(cart),str(button.resolve()),json.dumps(opts),str(key),
                             module='tools.poppy_run')


def cases():
    for path in ('retrieve','seen','pickle',*BED):
        yield path,0,None,True
    for path in ('keep','leave','cancel','back','up','repeat','hide'):
        yield path,0,None,False
    for delay in (-40,75):
        for path in ('retrieve','seen','pickle','keep','leave'):
            yield path,delay,None,False
    for path in ('retrieve','keep','leave'):
        yield path,0,0x408,False


def name(path,delay,key,cold):
    return ('other-'if key else '')+path+(f'{delay:+d}'if delay else '')


def record(root=ROOT):
    base=p.parent()
    trial=p.build(base)
    check(p.r.sha(trial)==SHA,'Wrong Poppy')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as stream:
        stream.write(trial)
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(p.s.orders.proof.k.u.pub.p.probes,root,trial)]
        for args in cases():
            for tag,cart in [('control',base),('trial',trial)]:
                jobs.append(pool.submit(capture,root/tag/name(*args),cart,*args))
        for job in jobs:
            job.result()


def earlier(root=ROOT):
    cart=(root/'test.sfc').read_bytes()
    check(p.r.sha(cart)==SHA,'Wrong replay image')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(t.walk.capture,root/'earlier/loop',cart,t.loop(),t.SHOTS,
                          checkpoints=[LO],ram=[t.START,*t.SHOTS,9053,9295,9545,9883])]
        for path,(_,_,entry,tick,_)in t.FLOORS.items():
            jobs.append(pool.submit(t.walk.capture,root/'earlier'/path,cart,t.floor(path),[9460,tick],
                                    checkpoints=[LO],ram=[t.START,9460,entry,tick,tick+6]))
        for job in jobs:
            job.result()


# Single-frame confirm presses around entry to each menu.
OPEN={'first':10702,'repeat':11070,'take':10953}


def edge(menu,offset):
    tick=OPEN[menu]
    tape=schedule('repeat'if menu=='repeat'else 'retrieve')[0]
    button=tick+offset
    return tape[:button]+bytes([8])+bytes([255])*(tick+74-button)


OFFSETS=(-1,0,1,2,3,4,5,6,7,8,12,20)


def boundaries(root=ROOT,offsets=OFFSETS):
    state=p.prior.ROOT/'trial/loop/s8270.bin'
    check(p.r.sha(state.read_bytes())==t.STATE,'Wrong menu checkpoint')
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for menu,tick in OPEN.items():
            for offset in offsets:
                for tag,cart in [('control',p.parent()),('trial',(root/'test.sfc').read_bytes())]:
                    d=root/'edges'/tag/f'{menu}{offset:+d}'
                    jobs.append(pool.submit(t.walk.capture,d,cart,edge(menu,offset),state=state,ram=[tick-1,tick+20]))
        for job in jobs:
            job.result()


LONG_SHOTS=(10255,11000,12068,12110,12155,12198,12245,12293,14150,19651)
LONG_SAMPLES=(8200,9000,10000,11000,11821,11822,11824,12050,14000,19651)


def carry(path):
    from . import oregano_escape_town as prison
    check(path in ('left','right'),'Wrong cabinet')
    tape,shots,actions=schedule(path)
    entry=tape[:actions[4]+50]+p.s.orders.w.sisters.moves(('r8 'if path=='left'else 'l16 ')+'w30')
    delay=len(entry)-7799
    later=bytes(255 if n is None else n for n in prison.tape(True))
    return (entry+later[7799:],shots[:4]+[n+delay for n in LONG_SHOTS],
            [actions[4]+20,*[n+delay for n in LONG_SAMPLES]],delay)


def rescue(root=ROOT):
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for path in ('left','right'):
            tape,shots,samples,_=carry(path)
            for tag,cart in [('control',p.parent()),('trial',(root/'test.sfc').read_bytes())]:
                jobs.append(pool.submit(t.walk.capture,root/'long'/tag/path,cart,tape,shots,
                                        checkpoints=[7700],ram=samples))
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
