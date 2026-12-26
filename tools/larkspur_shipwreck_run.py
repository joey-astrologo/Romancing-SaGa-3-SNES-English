"""Two controller approaches, then a dialogue fixture at the first battle turn."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
from . import larkspur_shipwreck as s,larkspur_storm_run as g
from .remaster import check

r,walk,move=s.r,g.walk,g.move
LEADS=g.LEADS
TURNS={'julian':162398,'monika':170360}
ARRIVE={'julian':167205,'monika':179228}
STEPS={'julian':'l18 u25 l142 w52 d20 r43 d125 w180 u17 l90 w180 l35 u16 l100 d64 l292 u95 w70 u10 r78 w600',
       'monika':'u48 l100 d64 l260 u104 w24 l30 u95 w120 r76 w315 w460'}
TAPS={'julian':[167948],'monika':[179649,179864,180048,180282,180490,180691,180940,181200,181483,181846,182158,182463]}
HP={'julian':(470,235,235,235,235,81,69),'monika':(470,235,235,235,235,81,95)}


def tape(lead):
    start=g.plan(lead,'stock')[0]+move(STEPS[lead])
    check(len(start)==TURNS[lead],'Changed deck walk')
    battle=start+move('p4600'if lead=='julian'else'p6600 w490 p1620')
    taps=TAPS[lead]
    data=bytearray(battle+bytes([255])*(taps[-1]+630-len(battle)))
    for tick in taps:
        data[tick:tick+3]=move('a3')
    if lead=='julian':
        data[167421:167424]=move('a3')
    data[-110:-96]=move('d14')
    return bytes(data)


def shots(lead):
    return [TURNS[lead],*([167520]if lead=='julian'else[]),*[t-65 for t in TAPS[lead]]]


def worker(digest,path,opts,lead):
    def setup(t,ptr):
        if t==TURNS[lead]:
            for i,hp in enumerate(HP[lead]):
                dest=ptr+0x2014+128*i
                check(ctypes.string_at(dest,4)==hp.to_bytes(2,'little')*2,'Different ship fight')
                ctypes.memmove(dest,(1 if i<5 else 999).to_bytes(2,'little')*2,4)
    walk.worker(digest,path,opts,before_sample=setup)


def capture(folder,cart,lead):
    t=g.TALK[lead]
    state=g.s.FINAL/'trial'/lead/'stock'/f's{t}.bin'
    data=tape(lead)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(data)
    anchors=[TURNS[lead]-1,ARRIVE[lead]-6]
    opts=dict(lo=t,state=str(state.resolve()),shots=[*shots(lead),len(data)],
              ram=[t,*shots(lead)],checkpoints=anchors,sha=r.sha(data))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                          lead,module='tools.larkspur_shipwreck_run')


def record(folder,cart):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/lead,cart,lead)for lead in LEADS]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
