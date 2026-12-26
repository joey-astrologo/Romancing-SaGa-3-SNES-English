"""Cold controller walks and two guard dialogue substitutions on map 256."""
import ctypes
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
from . import clover as c,fennel_route as route,fennel_input
from .remaster import check

walk=c.prior.t.t.t.walk
ROOT=c.ROOT/'paired'
SHA='5d59a5b0d5e52dcbbec788bf31ed51cb454269a8aff3d24ba75db560fbbe6010'
STATE='bc03ce1ef09ca20a32a7f644c47792dbea13767b133afb17ba473c2a69527638'
LO=8270
START=8716
PATHS={'east':('d32 l155 u64 ',0x402,8935,9047,'d32'),
       'west':('d32 l235 u64 ',0x402,9031,9167,'d32'),
       'guard':('d32 l205 u38 ',0x415,8975,9151,'r32')}


@lru_cache(None)
def approach():
    buttons=bytearray(route.tape('katarina',START))
    for n,key in fennel_input.presses(c.parent(),'katarina').items():
        buttons[n]=255 if key is None else key
    return bytes(buttons)


def schedule(path,delay=0):
    moves,_,_,stop,leave=PATHS[path]
    first=approach()+c.s.orders.w.sisters.moves(moves)
    tape=first+b'\xff'*(stop+delay-len(first))+c.s.orders.w.sisters.moves('a3 w40 '+leave+' w40')
    return tape,stop+delay


def worker(digest,path,settings,key):
    key=int(key)
    def redirect(tick,ptr):
        if tick==START:
            check(key in (0x416,0x417) and ctypes.string_at(ptr+0xda92,3)==c.h('041546'),'Wrong guard')
            ctypes.memmove(ptr+0xda93,bytes([key%256]),1)
    walk.worker(digest,path,settings,before_sample=redirect)


def capture(folder,cart,path,delay=0,key=None,state=None):
    tape,shot=schedule(path,delay)
    ram=[START,PATHS[path][2],shot,shot+6]
    if state:
        check(c.r.sha(state.read_bytes())==STATE,'Unexpected corridor')
    if key is None:
        walk.capture(folder,cart,tape,[shot],state=state,checkpoints=[]if state else [LO],ram=ram)
        return
    check(state and path=='guard' and key in (0x416,0x417),'Wrong assisted route')
    button=folder.with_suffix('.keys')
    folder.parent.mkdir(parents=True,exist_ok=True)
    with button.open('xb')as f:
        f.write(tape)
    opts=dict(lo=LO,state=str(state.resolve()),shots=[shot,len(tape)],ram=ram,checkpoints=[],sha=c.r.sha(tape))
    walk.road.g.h._capture(folder,cart,c.r.sha(cart),str(button.resolve()),json.dumps(opts),str(key),
                           module='tools.clover_run')


LOOP=('d32 l155 u64 w80 a3 w35 d24 l48 u32 w100 a3 w35 d16 l32 u64 w100 a3 w35 d40 r232 u64 ')
SHOTS=(9047,9289,9539,10060,11874)


@lru_cache(None)
def loop():
    from . import oregano_escape_town as prison
    tape=approach()+c.s.orders.w.sisters.moves(LOOP)
    check(len(tape)==9913,'Wrong corridor length')
    later=bytes(255 if k is None else k for k in prison.tape(True))
    return tape+later[9039:11600]


def cases():
    for path in PATHS:
        yield path,0,None
        yield path,-70,None
    for k in (0x416,0x417):
        for delay in (0,-70,120):
            yield 'guard',delay,k


def case(path,delay,key):
    return (path if key is None else f'{key:X}')+f'_{delay}'


def record(root=ROOT):
    base=c.parent()
    trial=c.build(base)
    check(c.r.sha(trial)==SHA,'Wrong Clover')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as stream:
        stream.write(trial)
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(c.s.orders.proof.k.u.pub.p.probes,root,trial)]
        for side,cart in [('control',base),('trial',trial)]:
            jobs.append(pool.submit(walk.capture,root/side/'loop',cart,loop(),SHOTS,
                                    checkpoints=[LO],ram=[START,*SHOTS,9053,9295,9545,9883]))
        for job in jobs:
            job.result()


def branches(root=ROOT):
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for side,cart in [('control',c.parent()),('trial',(root/'test.sfc').read_bytes())]:
            d=root/side
            for args in cases():
                jobs.append(pool.submit(capture,d/case(*args),cart,*args,d/'loop'/f's{LO}.bin'))
        for job in jobs:
            job.result()


def earlier(root=ROOT):
    t=c.prior.t
    cart=(root/'test.sfc').read_bytes()
    check(c.r.sha(cart)==SHA,'Wrong earlier replay cart')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(t.capture,root/'earlier'/story/str(gap)/name,cart,story,gap,name)
              for story,gap,name in t.cases()]
        for job in jobs:
            job.result()


STAIRS='d32 l76 u230 r96 u40 l40 w170 l83 '
FLOORS={'throne':('d230 l95 u60 w180 u218 w100',0x909,10243,10366,'d32'),
        'table':('d415 w190 d24 r80 w160',0x415,10154,10352,'l32'),
        'stairs':('d230 l255 w80 r55 d152 l45 w160',0x415,10266,10460,'r32')}


def floor(path):
    travel,_,_,tick,leave=FLOORS[path]
    start=approach()+c.s.orders.w.sisters.moves(STAIRS+travel)
    check(len(start)==tick,'Wrong lower floor')
    return start+c.s.orders.w.sisters.moves('a3 w40 '+leave+' w40')


def floors(root=ROOT):
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for side,cart in [('control',c.m.parent()),('trial',(root/'test.sfc').read_bytes())]:
            for path,(_,_,entry,tick,_)in FLOORS.items():
                jobs.append(pool.submit(walk.capture,root/side/path,cart,floor(path),[9460,tick],
                                        checkpoints=[LO],ram=[START,9460,entry,tick,tick+6]))
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
