"""Take the central staircase without reuniting first."""
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_warning as s,larkspur_storm_run as g
from .remaster import check

r,walk,move=s.r,g.walk,g.move
LEADS=g.LEADS
STEPS={'julian':'l48 d64 l292 u95 w70 u10 r78 w235',
       'monika':'l40 u25 l146 w50 d20 r43 d125 w180 u17 l90 w180 l35 u16 l100 d64 l292 u95 w70 u10 r78 w235'}
PRESS={'julian':159427,'monika':168646}


def plan(lead):
    before=g.prefix(lead)+move(STEPS[lead])
    check(len(before)==PRESS[lead],'Wrong turn')
    return before+move(('a3'if lead=='julian'else'b3')+' w210 d16 w60'),[len(before)-32]


def capture(folder,cart,lead):
    data,shots=plan(lead)
    walk.capture(folder,cart,data,shots,state=g.state(lead),ram=[g.BEFORE[lead],*shots])


def record(folder,cart):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/lead,cart,lead)for lead in LEADS]
        for job in jobs:
            job.result()


def alternate(folder,cart,lead):
    import json
    data,shots=plan(lead)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=g.BEFORE[lead],state=str(g.state(lead).resolve()),shots=[*shots,len(data)],
              ram=[g.BEFORE[lead],*shots],checkpoints=[],sha=r.sha(data))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                           lead,module='tools.larkspur_warning_run')


def worker(digest,path,opts,lead):
    import ctypes
    actor=0 if lead=='julian'else 6
    def setup(t,ptr):
        if t==g.BEFORE[lead]:
            check(ctypes.string_at(ptr+0xf300,8)==g.g.ENCODE(actor,'stock'),'Wrong player')
            ctypes.memmove(ptr+0xf300,g.g.ENCODE(actor,'Luna'),8)
    walk.worker(digest,path,opts,before_sample=setup)


def edited(folder,cart):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(alternate,folder/lead,cart,lead)for lead in LEADS]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
