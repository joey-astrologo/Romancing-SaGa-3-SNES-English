"""Walk from the original Julian checkpoint to Monika's chamber in Loanne."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
from . import orchid_staff_run as u,delphinium as b,chicory_assist as names
from .remaster import check

r=b.r
ROOT=r.WORK/'larkspur-quarters'
WALK='d30 w120 d50 w101 l95 u230 r162 w220 r40 d60 l125 d224 w75 u32 r87 u80 w160 r130 u133 w50'
FIRST=u.c.START
TAPE=u.prep(FIRST)+u.move(WALK)
START=len(TAPE)
PATHS={'guard':'l16 u140 w35 d8 r60 d3 r30','lady':'l175 r36 u84 l12 w10'}
FLAGS={'morning':{0xf484:12},'brother':{0xf482:0,0xf484:12},'name':{0xf4aa:0x64},'escape':{0xf4aa:0x84}}
BASE={0xf482:0xc0,0xf484:0,0xf4aa:0x74}


def worker(digest,path,opts,route,name):
    def setup(tick,ptr):
        if tick!=START:
            return
        check(ctypes.string_at(ptr+0xf300,8)==names.encoded(0,'stock')and
              all(ctypes.string_at(ptr+i,1)==bytes([n])for i,n in BASE.items()),'Unexpected Julian setup')
        for addr,val in FLAGS.get(route,{}).items():
            ctypes.memmove(ptr+addr,bytes([val]),1)
        if name!='stock':
            ctypes.memmove(ptr+0xf300,names.encoded(0,name),8)
    u.c.walk.worker(digest,path,opts,before_sample=setup)


def capture(folder,cart,state,route,name,buttons,shots):
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(buttons)
    opts=dict(lo=START,state=str(state.resolve()),shots=[*shots,len(buttons)],checkpoints=[],ram=[START,*shots],sha=r.sha(buttons))
    u.c.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),route,name,
                              module='tools.larkspur_quarters_run')


if __name__=='__main__':
    worker(*sys.argv[1:])


STATE_SHA='74c26ffa99ee06f36b0a8b5c3824c13e44ead41b174ccb5efa2471e970a5588f'
RAM_SHA='f0c3e94d0592a506397a24f18bbdaa5c3c848b59dae928131e8710b4890b8f24'
NAMES=('stock','typed','I','Luna','WWWWWWWW')
ROUTES=('guard','lady','morning','brother','name','escape')


def plan(route,english):
    to_guard=route in ('guard','morning')
    keys=bytearray(TAPE+u.move(PATHS['guard'if to_guard else'lady']))
    check(len(keys)==(137749 if to_guard else 137774),'Wrong arrival')
    times={'guard':[137929,138109],'morning':[137929],'brother':[137954,138134],
           'lady':[137954,138284,138464,138644,138824,139004],
           'escape':[137954,138134,138314,138494,138764,138874,139034],
           'name':[137954]}[route]
    keys.extend(bytes([255])*(times[-1]+(940 if route=='lady'else 280)-len(keys)))
    shots=[t-35 for t in times]
    if route in ('guard','brother')and not english:
        times=times[1:]
    if route=='escape'and english:
        times.remove(138874)
    for t in ([137749]if to_guard else [])+times:
        keys[t:t+3]=u.move('a3')
    return bytes(keys),shots


def cases():
    for route in ROUTES:
        for name in (NAMES if route in ('escape','name','lady')else ('stock',)):
            yield route,name


def approach(folder,cart):
    u.c.walk.capture(folder,cart,TAPE+b'\xff'*10,[],state=u.state(FIRST),checkpoints=[START])
    path=folder/f's{START}.bin'
    check(r.sha(path.read_bytes())==STATE_SHA and r.sha((folder/f'w{START}.bin').read_bytes())==RAM_SHA,'Different approach')
    return path


def paired(root,base,trial,*,routes=ROUTES):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for side,cart in [('control',base),('trial',trial)]:
            folder=root/side
            state=approach(folder/'door',cart)
            for route,name in cases():
                if route in routes:
                    jobs.append(pool.submit(capture,folder/route/name,cart,state,route,name,*plan(route,side=='trial')))
        for job in jobs:
            job.result()


def record(folder,cart):
    state=approach(folder/'door',cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/route/name,cart,state,route,name,*plan(route,True))for route,name in cases()]
        for job in jobs:
            job.result()
