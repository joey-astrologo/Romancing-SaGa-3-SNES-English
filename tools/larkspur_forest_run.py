"""Continue Julian's original journey through the forest and to the cave."""
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_forest as s,larkspur_quarters_run as q

r=s.r
BASE=q.ROOT/s.q.SHA[:8]/'trial'/f'door/s{q.START}.bin'


def plan():
    first,shots=q.plan('lady',True)
    keys=bytearray(first+bytes([255])*920)
    for t in (140031,140595):
        keys[t:t+3]=q.u.move('a3')
    return bytes(keys),[*shots,139944,140465]


def worker(digest,path,opts,name):
    import ctypes
    def setup(tick,ptr):
        if tick!=q.START:
            return
        s.check(ctypes.string_at(ptr+0xda92,2)==s.h('0432') and ctypes.string_at(ptr+0xf485,1)==b'\0','Wrong speaker')
        for addr,value in [(0xda92,s.h('0422')),(0xf482,b'\x00'),(0xf485,b'\xc0'),(0xf000,b'\x06'),
                           (0xf300,q.names.encoded(6,name))]:
            ctypes.memmove(ptr+addr,value,len(value))
    q.u.c.walk.worker(digest,path,opts,before_sample=setup)


def altplan():
    keys=q.TAPE+q.u.move(q.PATHS['lady'])
    taps=[137954+180*n for n in range(8)]
    taps+=[taps[-1]+350+180*k for k in range(4)]
    taps+=[taps[-1]+1310+180*k for k in range(4)]
    tape=bytearray(keys+bytes([255])*(taps[-1]+290-len(keys)))
    for t in taps:
        tape[t:t+3]=q.u.move('a3')
    return bytes(tape)+q.u.move('w140 r70 l80 d70 a3 w30'),[t-35 for t in taps]


def alternative(folder,cart,name):
    import json
    keys,shots=altplan()
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as handle:
        handle.write(keys)
    opts=dict(lo=q.START,state=str(BASE.resolve()),shots=[*shots,len(keys)],checkpoints=[],ram=[q.START,*shots],sha=r.sha(keys))
    q.u.c.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),name,
                                  module='tools.larkspur_forest_run')


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


def cases():
    for lead,names in [('julian',q.NAMES),('monika',('stock','Luna','WWWWWWWW'))]:
        for name in names:
            yield lead,name


def capture(folder,cart,lead,name):
    if lead=='monika':
        alternative(folder,cart,name)
    else:
        q.capture(folder,cart,BASE,'lady',name,*plan())


def record(folder,cart):
    s.check(r.sha(BASE.read_bytes())==q.STATE_SHA,'Changed door')
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/lead/name,cart,lead,name)for lead,name in cases()]
        for job in jobs:
            job.result()


def paired(root,control,trial):
    for k,cart in [('control',control),('trial',trial)]:
        record(root/k,cart)
