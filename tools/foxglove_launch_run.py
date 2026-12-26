"""Replay each alternate landing with the original destination selector."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import foxglove_launch as t
from .remaster import check

u=t.previous
r,c,decode=u.r,u.c,u.decode
ROOT=t.ROOT/'paired'
SHA='d868c8664d8157fb5c871074db97262790365cef3988bbdbe80f95a8b08d271f'
WALK=u.WALK[:u.DOCK]
ALL=('walk','regular','611-leave','611-back','611-board','612-leave','612-back','612-village',
     '612-first','612-known','612-both')


def fixture(key):
    changes={0xf4b7:(0,0x10 if key.startswith('611')else 0x20)}
    if key in ('612-known','612-both'):
        changes[0xf4ae]=(0,13)
    if key in ('612-village','612-both'):
        changes[0xf4c7]=(0x70,0x78)
    return changes


def inputs(key):
    if key=='walk':
        return 0,WALK+b'\xff'*30,[21950,25200,u.DOCK]
    if key=='regular':
        suffix,shots=u.u.commands(6,'cancel')
        return u.DOCK,WALK+suffix,shots
    option=key.split('-')[1]
    path='D54 w10 A3 w219 A3 w219 A3 w111 '
    path+='D3 w105 'if option=='leave'else 'w108 '
    path+='B3 'if option=='back'else 'A3 '
    path+='w151'if option in ('back','leave')else 'w1800'
    if key in ('611-board','612-known'):
        return u.DOCK,WALK+decode(path+(' D100 A3 w871'if key=='611-board'else ' D100 w874')),[28036,28258,28480,29333]
    return u.DOCK,WALK+decode(path),[28036,28258,28480]


def record(root,cart,en,key):
    folder=root/('trial'if en else'base')/key
    lo,tape,shots=inputs(key)
    if key=='walk':
        return c.capture(folder,cart,tape,shots,checkpoints=[u.DOCK],ram=shots)
    state=folder.parent/'walk'/f's{lo}.bin'
    if key=='regular':
        return c.capture(folder,cart,tape,shots,state=state,ram=[lo,*shots])
    path=folder.with_suffix('.keys')
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path),json.dumps(opts),module='tools.foxglove_launch_run')


def paired(root,control,trial,keys=ALL):
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            for addr,(old,new)in fixture(opts['key']).items():
                check(ctypes.string_at(ptr+addr,1)==bytes([old]),f'Wrong fixture at {addr:X}')
                ctypes.memmove(ptr+addr,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=before)
