"""Power-on recordings and assisted name and choice checks at the same tables."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from . import sumac as s
from .remaster import check

orders=s.orders
walk=orders.w.walk
ROOT=s.ROOT/'final'
SHA='56ebe70dc9ef96b08f3b229c0b8eedb78d6892ee045c9fa72e3d9be1e81d35ae'


def record(root=ROOT):
    cart=s.build(s.parent())
    check(s.r.sha(cart)==SHA,'Wrong trial')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(orders.capture,root,cart,hero)for hero in orders.FIRST]
        jobs.append(pool.submit(orders.proof.k.u.pub.p.probes,root,cart))
        for job in jobs:
            job.result()


NAMES=('stock','typed','I','W','Li','Luna','JulianA','WWWWWWWW')


def actor_name(role,name):
    actor,slot=s.NAMES[role]
    if name=='stock':
        return s.r.rom_bytes()[0x3d1480+slot*8:0x3d1488+slot*8]
    return orders.proof.k.u.w.v.camp_widths.encoded(actor if name=='typed'else name)


def prepare(ram,role,name,late=False):
    import ctypes
    check(ctypes.string_at(ram+0xf482,3)==s.h('c11110')and ctypes.string_at(ram+0xf4be,1)==b'\0'
          and ctypes.string_at(ram+0xf300,8)==actor_name(0,'stock'),'Wrong starting party')
    for offset,part in ((0xf000,bytes([s.NAMES[role][1]])),(0xf300,actor_name(role,name)),(0xf4be,bytes([role])),
                        (0xf482,s.h('0c0010'if late else {0:'c11110',4:'11c110',5:'1c1a10'}[role]))):
        ctypes.memmove(ram+offset,part,len(part))


def worker(digest,path,config,role,name,late=None):
    from unittest.mock import patch
    lib=walk.road.a.library()
    restore=lib.retro_unserialize
    def load(data,size):
        ok=restore(data,size)
        check(ok,'Cannot restore pub')
        prepare(lib.retro_get_memory_data(2),int(role),name,late)
        return ok
    with patch.object(lib,'retro_unserialize',load),patch.object(walk.road.a,'library',return_value=lib):
        walk.worker(digest,path,config)


@lru_cache(None)
def approach(hero):
    tape,start,_=orders.route(hero)
    return tape[:start]


@lru_cache(None)
def schedule(hero,role,choice):
    tape=bytearray(approach(hero))
    start=len(tape)
    steps=[start+150*i for i in range(7 if choice else 5)]
    tape.extend(b'\xff'*(steps[-1]+300-start))
    for n in steps:
        tape[n:n+3]=bytes([8])*3
    if choice and role!=5:
        tape[start+400:start+403]=bytes([5])*3
    return bytes(tape),steps


def rel(hero,role,name,choice):
    return f'{hero}/{s.NAMES[role][0]}/{name}/'+('decline'if choice else 'accept')


def capture(root,cart,hero,role,name,choice):
    import json
    folder=root/rel(hero,role,name,choice)
    tape,steps=schedule(hero,role,choice)
    start=steps[0]
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    state=orders.ROOT/hero/f's{start}.bin'
    opts=dict(lo=start,state=str(state.resolve()),shots=[*(n-15 for n in steps[1:]),len(tape)],
              checkpoints=[],ram=steps,sha=s.r.sha(tape))
    walk.road.g.h._capture(folder,cart,s.r.sha(cart),str(path.resolve()),json.dumps(opts),str(role),name,
                           module='tools.sumac_run')


def cases(names=NAMES):
    for hero in orders.FIRST:
        for role in ((0,4)if hero=='thomas'else (0,4,5)):
            for name in names:
                for choice in ((1,)if role==5 else (0,1)):
                    yield hero,role,name,choice


def assisted(root=ROOT/'names',names=NAMES):
    base=s.parent()
    trial=s.build(base)
    check(s.r.sha(trial)==SHA,'Wrong trial')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/side,cart,*case)for case in cases(names)
              for side,cart in (('control',base),('trial',trial))]
        for job in jobs:
            job.result()


def late(root):
    import json
    start=orders.route('khalid')[1]
    tape=bytearray(approach('khalid'))+bytearray([255])*2300
    steps=[start+i*200 for i in range(10)]
    for n in steps:
        tape[n:n+3]=bytes([8])*3
    state=orders.ROOT/'khalid'/f's{start}.bin'
    base=s.parent()
    for side,cart in [('control',base),('trial',s.build(base))]:
        folder=root/side
        path=folder.with_suffix('.keys')
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb')as stream:
            stream.write(tape)
        opts=dict(lo=start,state=str(state.resolve()),shots=[*(n-20 for n in steps[1:7]),len(tape)],
                  checkpoints=[],ram=steps,sha=s.r.sha(tape))
        walk.road.g.h._capture(folder,cart,s.r.sha(cart),str(path.resolve()),json.dumps(opts),'5','stock','late',
                               module='tools.sumac_run')


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
