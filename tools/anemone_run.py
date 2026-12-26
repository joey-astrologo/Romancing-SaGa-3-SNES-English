"""Exercise Gon's event on a controllable child actor in Muse's house."""
import ctypes
import json
import sys
from . import pidona_story_run as s, petunia as parent
from .remaster import check

r,c=parent.r,s.c
ROOT=r.WORK/'anemone'
PAIR=ROOT/'paired'


def inputs():
    start,tape,_=s.inputs('mitch',True)
    presses=[140221,140400,140580,140760,140940,141120,141300,141480]
    shots=[140218,*[n-20 for n in presses[1:]],141590]
    data=bytearray(tape[:140221]+b'\xff'*(141660-140221))
    for t in presses:
        data[t:t+3]=b'\x08'*3
    return start,bytes(data),shots


def record(root,cart,key,trial=False,walk=None):
    if key=='walk':
        return s.record(root,cart,trial)
    check(key in s.HEROES,'Unknown protagonist')
    start,data,shots=inputs()
    walk=walk or root
    side='trial'if trial else'base'
    folder=root/key/side
    state=walk/'walk'/side/f's{start}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=start,state=str(state.resolve()),shots=shots+[len(data)],checkpoints=[],ram=shots,
              sha=r.sha(data),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.anemone_run')


if __name__=='__main__':
    settings=json.loads(sys.argv[3])
    key=settings['key']
    def before(tick,ptr):
        def replace(addr,a,b):
            check(ctypes.string_at(ptr+addr,1)==bytes([a]),'Wrong byte '+hex(addr))
            ctypes.memmove(ptr+addr,bytes([b]),1)
        if tick==settings['lo']:
            for address,(old,new) in s.flags('mitch').items():
                replace(address,old,new)
        if tick==140218:
            replace(0xda93,0x57,0x7d)
            replace(0xf4c5,0x49,0x46)
            replace(0xf4be,1,int(key[-1]))
    c.worker(*sys.argv[1:],before_sample=before)
