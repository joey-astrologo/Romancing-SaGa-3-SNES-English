"""Visits to the bedside and the two traders, from a controller-only Yarmouth walk."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import hyacinth as a,lupine_run as prior
from .remaster import check

r,c,decode=a.r,prior.c,prior.decode
ROOT=a.ROOT/'aligned'
HALL,BED=41269,40280
PATH='D228 w58 R42 U303 L133 U37 R102 U113 w165 R52 U151 w185'
CASES=('walk','bed','merchant','late','trade','known')


def inputs(key,en):
    prefix=prior.q.route(True)
    if key=='bed':
        side=prefix+decode('D228 w100 U100 w152')
        check(len(side)==BED,'Wrong entry')
        return 39986,side+decode('U132 L140 D26 w7 L25 w9 A3 w181'),[40280,40614]
    street=prefix+decode(PATH)
    check(len(street)==HALL,'Wrong hall')
    if key=='walk':
        return 0,street+b'\xff'*35,[27860,33850,39540,39986,40464,40935,41269]
    if key in ('merchant','late'):
        return HALL,street+decode('U60 L32 w1 U8 w6 A3 w191 A3 w120'),[41530]
    return HALL,street+decode('U46 L76 U35 w10 A3 '+('w157 A3 w157 'if en else'w317 ')+'A3 w179'),(
        [41582,41742]if en else[41742])


def record(side,cart,key,en):
    path=side/key
    lo,tape,shots=inputs(key,en)
    if key=='walk':
        return c.capture(path,cart,tape,shots,checkpoints=[39986,HALL],ram=shots)
    state=side/'walk'/f's{lo}.bin'
    ram=[lo,*shots]
    if key in ('trade','known'):
        ram.extend(range(41450,41472))
    if key not in ('late','known'):
        return c.capture(path,cart,tape,shots,state=state,ram=ram)
    file=path.with_suffix('.keys')
    with file.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],ram=ram,checkpoints=[],sha=r.sha(tape),late=key=='late')
    c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),module='tools.hyacinth_run')


def paired(root,control,trial):
    def one(en):
        for key in CASES:
            record(root/('trial'if en else'base'),trial if en else control,key,en)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(one,[False,True]))


if __name__=='__main__':
    import sys,ctypes
    config=json.loads(sys.argv[3])
    def prepare(tick,ptr):
        if tick==HALL:
            addr,val=(0xf4d6,4)if config['late']else(0xf470,16)
            check(ctypes.string_at(ptr+addr,1)==bytes(1),'Unexpected grant or stage')
            ctypes.memmove(ptr+addr,bytes([val]),1)
    c.worker(*sys.argv[1:],before_sample=prepare)
