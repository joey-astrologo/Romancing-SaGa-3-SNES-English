"""Exercise the two return journeys from the cargo scene, with live names."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
from . import larkspur_storm as s,larkspur_guardian_run as g
from .remaster import check

r,walk,move=s.r,g.walk,g.move
LEADS=('julian','monika')
BEFORE={'julian':158535,'monika':166735}
APPROACH={'julian':'d16 r80 w285 r20 u71 r99 a3 w114 d19 r15 u12 w85',
          'monika':'l40 u25 l146 w50 d20 r43 d125 w180 u17 l90 w180 l32 d14 a3 w172'}
TALK={'julian':159354,'monika':167872}
STATE={'julian':'702fd09034567805a71de438c7afeb9b6bf6a995465478c8d8aa6899ae70014d',
       'monika':'e8047d8fbcf7cfd09f474548d2c24471545abf276544485d93c5f1eeec33ba95'}
NAMES=('stock',*g.NAMES)
CASES=tuple((lead,name)for lead in LEADS for name in NAMES)


def prefix(lead):
    return (g.tape()[:158535] if lead=='julian' else
            g.monika()[0][:162434]+g.ship.plan('hold')[0][162434:])


def approach():
    # The earlier stock Julian capture already ends in his cargo hold.
    prior=g.ship.prior
    tape=prefix('monika')+move('w10')
    path=s.ROOT/'monika.keys'
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=prior.START,state=str(prior.v.state('julian','stock').resolve()),
              shots=[162444,163875,165316,len(tape)],ram=[162434],
              checkpoints=[162434,166735],sha=r.sha(tape))
    walk.road.g.h._capture(s.ROOT/'monika',s.parent(),s.guardian.SHA,str(path.resolve()),json.dumps(opts),
                          'monika','stock',str(prior.choice_pc()),module='tools.larkspur_dark_run')


def state(lead):
    folder=g.s.FINAL/'trial/stock'if lead=='julian'else s.ROOT/'monika'
    path=folder/f's{BEFORE[lead]}.bin'
    check(r.sha(path.read_bytes())==STATE[lead],'Different cargo checkpoint')
    return path


def plan(lead,name):
    data=prefix(lead)+move(APPROACH[lead])
    t=TALK[lead]
    check(len(data)==t,'Changed return')
    return data+move('a3 w500 '+('b3'if name=='I'else'a3')+' w210 d16 w60'),[t+95,t+405]


def worker(digest,path,opts,lead,name):
    def setup(t,ptr):
        if t==TALK[lead]:
            actor=6 if lead=='monika'else 0
            check(ctypes.string_at(ptr+0xf300,8)==g.ENCODE(actor,'stock'),'Wrong evacuation speaker')
            if name!='stock':
                ctypes.memmove(ptr+0xf300,g.ENCODE(actor,name),8)
    walk.worker(digest,path,opts,before_sample=setup)


def capture(folder,cart,lead,name):
    tape,shots=plan(lead,name)
    t=TALK[lead]
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    statepath=state(lead)if name=='stock'else folder.parent/'stock'/f's{t}.bin'
    opts=dict(lo=int(statepath.stem[1:]),state=str(statepath.resolve()),shots=[*shots,len(tape)],
              ram=[t,*shots,t+110,t+468,t+580],checkpoints=[t]if name=='stock'else[],sha=r.sha(tape))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                          lead,name,module='tools.larkspur_storm_run')


def record(folder,cart,workers=2):
    with ThreadPoolExecutor(workers)as pool:
        for name in NAMES:
            jobs=[pool.submit(capture,folder/lead/name,cart,lead,name)for lead in LEADS]
            for job in jobs:
                job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
