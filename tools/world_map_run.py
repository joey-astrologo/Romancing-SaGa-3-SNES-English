"""Use the Loanne checkpoint for ordinary travel, the eastern map and all labels."""
import ctypes,json,sys
from unittest.mock import patch
from . import cumin_walk as c,world_map as w
from .remaster import check
r=w.r
START=r.WORK/'atlas/start'
STOPS=w.routes(r.rom_bytes())
STRIDE=16


def folder(cart,key):
    return w.ROOT/r.sha(cart)[:8]/(key+'-checked' if key=='travel' else key+'-markers')


def record(cart,key):
    path=folder(cart,key)
    start=18540 if key=='sweep' else 18145
    state=START/f's{start}.bin'
    shots,ram=[],[]
    if key=='travel':
        tape=(r.WORK/'atlas/start.keys').read_bytes()
        check(r.sha(tape)=='f7a79922cb47df25877094f6b7aa7a54b54cb6c68a5ddfa85c64b53f64ac8679','Loanne route')
        shots=[18540,18845,19099,19200]
        ram=[18540,18960,19010,19060,19120]
    else:
        check(key in ('sweep','xuan','huang'),'Unknown map case')
        n=len(STOPS)*STRIDE if key=='sweep' else 370
        tape=b'\xff'*(start+n)
    opt=dict(lo=start,state=str(state),checkpoints=[],shots=shots+[len(tape)],ram=ram,sha=r.sha(tape),key=key)
    f=path.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with f.open('xb')as out:
        out.write(tape)
    c.road.g.h._capture(path,cart,r.sha(cart),str(f),json.dumps(opt),module='tools.world_map_run')


def worker():
    args=json.loads(sys.argv[3])
    key=args['key']
    parties=bytearray()
    def before(tick,ptr):
        if key=='travel':
            party=ctypes.string_at(ptr+0xf000,0x500)
            parties.extend(bytes.fromhex(r.sha(party[:0x30a]+party[0x30e:])))
            return
        def put(pos,data):
            ctypes.memmove(ptr+pos,bytes(data),len(data))
        if key=='sweep':
            i,at=divmod(tick-18540,STRIDE)
            if at==0:
                put(0x16a69,[0])
                put(0x3ae,[1])
            if at==6:
                _,_,_,slot,x,y,size=STOPS[i]
                a,b=(size&15)*8,(size>>4)*8
                put(0x16a65,[x,y,a,b,1,slot])
                put(0x3a2,[max(16,min(240,x+a//4))])
                put(0x3a0,[min(192,y+min(b//4,b-8))])
            if at==15:
                data=ctypes.string_at(ptr,0x20000)
                with open(f'{i}.bin','wb')as out:
                    out.write(data[0x39e:0x3f0]+data[0x100be:0x1019e]+data[0x102de:0x103be])
            return
        if tick==18190:
            check(ctypes.string_at(ptr+0x130e,1)==b'\x3c','Unexpected Loanne origin')
            put(0x130e,[114 if key=='xuan' else 115])
            flag=ctypes.string_at(ptr+0xf47e,1)[0]
            put(0xf47e,[flag|0x30])
    old=c.road.core.run
    def run(*a,**kwargs):
        if key=='sweep':
            kwargs['extra_frames']={i*STRIDE+15:f'{i}.png'for i in range(len(STOPS))}
        old(*a,**kwargs)
    with patch.object(c.road.core,'run',run):
        c.worker(*sys.argv[1:],before_sample=before)
    if parties:
        with open('party.bin','wb')as file:
            file.write(parties)


if __name__=='__main__':
    worker()
