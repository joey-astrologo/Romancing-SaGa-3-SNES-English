"""Ellen visits Khalid twice in the same session, using only the controller."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from . import lovage as l
from .remaster import check

s=l.s
sis=l.previous.orders.w.sisters
walk=sis.walk
ROOT=l.ROOT/'paired'
SHA='c22a0e1a67f50e4fe24cac3b5a9fd5cf2ab0f7a029b2dd841397d6cab021deae'
PUB,HELLO,JULIAN,THOMAS=224598,224710,225246,226816
EXTRA=(100,700)


@lru_cache(None)
def approach():
    data=sis.approach('ellen')+sis.moves(l.previous.orders.FIRST['khalid'])
    check(len(data)==HELLO,'Wrong first visit')
    data+=sis.moves('a3 w197 a3 w197 d20 l32 d53 l11 w20')
    check(len(data)==JULIAN,'Wrong Julian position')
    data+=sis.tape('ellen',True)[PUB:]+sis.moves(l.previous.orders.FIRST['thomas'])
    check(len(data)==THOMAS,'Wrong Thomas position')
    data+=sis.moves('a3 w197 '*5+'w95 d3 w102 '+'a3 w197 '*19+'w200')
    return data+sis.moves(l.previous.orders.CROSS['thomas'])


def ending(trial):
    data=bytearray([255])*2300
    for t in (*range(0,2000,200),*(EXTRA if trial else ())):
        data[t:t+3]=bytes([8])*3
    return bytes(data)


def shots(start,trial):
    return [PUB+1,HELLO+180,JULIAN+280,THOMAS+1150,THOMAS+2750,
            *[start+i-31 for i in sorted([*range(200,1800,200),*(EXTRA if trial else ())])]]


def capture(root,cart,trial,state=None):
    tape=approach()+ending(trial)
    n=len(approach())
    walk.capture(root/('trial'if trial else 'control'),cart,tape,shots(n,trial),state=state,
                 checkpoints=[HELLO,JULIAN,THOMAS,n],ram=[HELLO+200,THOMAS+4800,
                    *(n+t for t in range(200,2000,200)),*(n+i for i in range(630,638))])


def record(root=ROOT,state=None):
    base=l.parent()
    trial=l.build(base)
    check(l.r.sha(trial)==SHA,'Wrong experimental cartridge')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(capture,root,cart,flag,state)for flag,cart in ((False,base),(True,trial))]
        if not state:
            jobs.append(pool.submit(l.previous.orders.proof.k.u.pub.p.probes,root,trial))
        for job in jobs:
            job.result()


def alternatives(root=ROOT):
    """Vary only Julian and Thomas flags at the first greeting checkpoint."""
    import json
    state=root/'control'/f's{HELLO}.bin'
    def run(side,cart,flags):
        folder=root/'branches'/side/flags
        path=folder.with_suffix('.keys')
        path.parent.mkdir(exist_ok=True,parents=True)
        if flags=='1c1a10':
            tape=approach()[:HELLO]+sis.moves('a3 w147 '*6+'a3 w300')
            ticks=[150*i for i in range(1,7)]
        else:
            tape=approach()[:HELLO+400]
            ticks=[200]
        with path.open('xb')as out:
            out.write(tape)
        setting=dict(lo=HELLO,state=str(state.resolve()),shots=[*(HELLO+t-15 for t in ticks),len(tape)],
                     checkpoints=[],ram=[HELLO,*(HELLO+t for t in ticks)],sha=l.r.sha(tape))
        walk.road.g.h._capture(folder,cart,l.r.sha(cart),str(path.resolve()),json.dumps(setting),flags,
                               module='tools.lovage_run')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(run,side,cart,flags)for side,cart in [('control',l.parent()),('trial',l.build(l.parent()))]
              for flags in ('2c1110','1c0010','1c1a10')]
        for job in jobs:
            job.result()


def worker(digest,path,config,flags):
    import ctypes
    from unittest.mock import patch
    lib=walk.road.a.library()
    restore=lib.retro_unserialize
    def load(data,size):
        ok=restore(data,size)
        check(ok,'Cannot load first greeting')
        addr=lib.retro_get_memory_data(2)+0xf482
        check(ctypes.string_at(addr,3)==l.h('1c1110')and flags in ('2c1110','1c0010','1c1a10'),
              'Unexpected party')
        ctypes.memmove(addr,l.h(flags),3)
        return ok
    with patch.object(lib,'retro_unserialize',load),patch.object(walk.road.a,'library',return_value=lib):
        walk.worker(digest,path,config)


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
