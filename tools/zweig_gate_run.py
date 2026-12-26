"""The duke's tournament, from the dock to the guard's three choices."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import zweig_gate as t, zweig_streets_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'safe'
GATE=29480
WALK=u.STREET+decode('U138 L206 U177 R37 U157 R54 U64 L182 w6 U16 w15')
MODS={'solo':(0xf319,2,1),'finished':(0xf4b0,0,0x0f),'monika':(0xf485,0x0c,0xc0)}
CASES=('walk','help','signup','monika','no','back','solo','finished')


def inputs(key):
    check(len(WALK)==GATE+12,'Changed approach')
    if key=='walk':
        return WALK+b'\xff'*32,[21950,27780,28440,GATE]
    shots=[29660]
    if key=='finished':
        return WALK+decode('A3 w197 A3 w184'),shots
    shots.extend([29860,30060])
    stem=WALK+decode('A3 w197 A3 w197 A3 w188 ')
    check(len(stem)==30083,'Wrong menu')
    if key=='monika':
        return stem+decode('A3 w197 A3 w197 A3 w307'),shots+[30240,30334,30440,30554]
    if key=='signup':
        return stem+decode('A3 w600'),shots
    if key=='help':
        return stem+decode('D3 w45 A3 w197 A3 w197 A3 w197 A3 w197 A3 w214'),shots+[30114,30280,30480,30680,30880]
    if key=='back':
        return stem+decode('B3 w232'),shots
    return stem+decode('D3 w29 D3 w38 A3 w159'),shots+[30139]


def record(side,cart,key):
    tape,shots=inputs(key)
    path=side/key
    if key=='walk':
        return c.capture(path,cart,tape,shots,checkpoints=[GATE],ram=shots)
    state=side/'walk'/f's{GATE}.bin'
    ram=[GATE,*shots]
    if key not in MODS:
        return c.capture(path,cart,tape,shots,state=state,ram=ram)
    file=path.with_suffix('.keys')
    with file.open('xb')as out:
        out.write(tape)
    opts=dict(lo=GATE,state=str(state.resolve()),shots=shots+[len(tape)],ram=ram,checkpoints=[],sha=r.sha(tape),key=key)
    c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),module='tools.zweig_gate_run')


def paired(root,control,image):
    def one(name,cart):
        for key in CASES:
            record(root/name,cart,key)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(one,'base',control),pool.submit(one,'trial',image)]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys,ctypes
    config=json.loads(sys.argv[3])
    def prepare(tick,ptr):
        if tick==GATE:
            addr,old,val=MODS[config['key']]
            check(ctypes.string_at(ptr+addr,1)==bytes([old]),'Changed state')
            ctypes.memmove(ptr+addr,bytes([val]),1)
    c.worker(*sys.argv[1:],before_sample=prepare)
