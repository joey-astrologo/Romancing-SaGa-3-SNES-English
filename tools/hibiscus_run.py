"""Status panel checks, with optional branch and rating settings."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import hibiscus as h,gardenia_run as prior,gardenia_cold as cold
from .remaster import check

r,g,SEAT=prior.r,prior.g,prior.SEAT
ROOT=r.WORK/'hibiscus'


def worker(digest,path,settings,assistance):
    changes=json.loads(assistance)
    def prepare(tick,ptr):
        if tick==SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2),'Unexpected flags')
            ctypes.memmove(ptr+0xf484,g.h('0c00'),2)
        if tick==136565:
            for addr,data in changes:
                raw=g.h(data)
                ctypes.memmove(ptr+addr,raw,len(raw))
    prior.t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def capture(folder,cart,tape,shots,*,funds=None,level=None):
    check(r.sha(prior.STATE.read_bytes())==prior.t.m.prior.STATES['yes'],'Wrong seat checkpoint')
    assists=[]
    if funds is not None:
        assists.append((0xf31c,funds.to_bytes(4,'little').hex()))
    if level is not None:
        assists.extend([(0xf4e2,f'{level:02x}'),(0xf4e6,f'{level:02x}'*2)])
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    opts=dict(lo=SEAT,state=str(prior.STATE.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[SEAT,136325,136565,136625,*shots],sha=r.sha(tape))
    prior.t.t.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                                      json.dumps(assists),module='tools.hibiscus_run')


PAIRED=ROOT/'paired'
LEVELS=(0,1,49,50,99,100,149,150,199,200,254,255)
FUNDS=(0,1,999,1000,9999,10000,10001,49999,50000,50001,99999,100000,99999999,
       100000000,100000001,100010000,110000000,117440511,117440512,125000000,200000000,
       999999999,1000000000,1200000000,2147483647,4294967295)
COMPARE=(9999,10000,99999999,100010000,117440511,1200000000,4294967295)
VISITS=('military','domestic','diplomacy','taxes','help','quit','back',
        'domestic-2','diplomacy-2','taxes-0','taxes-1','taxes-2')


def cases():
    for i,n in enumerate(FUNDS):
        yield f'funds-{n}',prior.schedule(6,end=137020),[136795],n,LEVELS[i%len(LEVELS)]
    for tick in (136677,136678,136679,136680,136681):
        for duration in (1,3,12):
            tape=bytearray(prior.schedule(6,end=137020))
            tape[136850:136853]=bytes([255])*3
            tape[tick:tick+duration]=bytes(duration)
            yield f'tap-{tick}-{duration}',bytes(tape),[136640],None,None
    for name in VISITS:
        tape,shots=prior.plan(dict(prior.cases())[name])
        yield name,tape,shots,None,None


def replay(root=PAIRED):
    cart=h.parent()
    test=h.build(cart)
    narrow=h.build(cart,7)
    check(r.sha(test)==h.SHA and r.sha(narrow)==h.NARROW,'Hibiscus digests')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(test)
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for side,image in (('control',cart),('trial',test)):
            (root/side).mkdir()
            jobs.append(pool.submit(g.engine.probes,root/side,image))
        for name,tape,shots,amount,level in cases():
            for side,image in (('control',cart),('trial',test),('narrow',narrow)):
                if side=='narrow'and amount not in COMPARE:
                    continue
                jobs.append(pool.submit(capture,root/side/name,image,tape,shots,funds=amount,level=level))
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
