"""Controller assignments on the assisted artisan route, including each full workshop."""
import json
from . import foxglove_orders as a
from .remaster import check

u,r,c=a.c.u,a.r,a.c.u.c
ROOT=a.ROOT/'timed'
SHA='296d78e364dba1fdc6bc4a6919e773985c58df3fb722e01861a27f97957c8209'
MAIN=('weapon','armor','weapons-full','armor-full')
ALL=(*MAIN,'weapon-slow','armor-slow','weapons-full-slow','armor-full-slow')
START=28364


def setup(key):
    check(key in ALL,'Unknown order')
    out={0xf4ca:(b'\x01',b'\x14'if key.startswith('weapons-full')else b'\x11')}
    if key.startswith('armor-full'):
        out[0xf4cb]=(b'\x00',b'\x40')
    return out


def inputs(key):
    lo,keys,shots=u.inputs('hire6',True)
    data=bytearray(keys)
    if key.startswith('armor'):
        data[29492:29495]=b'\x05'*3
    extra=90 if key.endswith('-slow')else 0
    if extra:
        data[29498:29498]=b'\xff'*extra
        data[29658+extra:29658+extra]=b'\xff'*extra
    return lo,bytes(data),shots[:-2]+[29497+extra,29642+2*extra]


def record(root,cart,en,key):
    folder=root/key/('trial'if en else'base')
    lo,tape,shots=inputs(key)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    seed=root/'craft'/('trial'if en else'base')
    opts=dict(lo=lo,state=str((seed/f's{lo}.bin').resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[lo,*shots],sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_orders_run')


def paired(root,base,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        u.record(root,trial if en else base,en,'craft')
        for key in keys:
            record(root,trial if en else base,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            for addr,(old,new)in setup(opts['key']).items():
                check(ctypes.string_at(ptr+addr,len(old))==old and len(old)==len(new),f'Wrong load {addr:04X}')
                ctypes.memmove(ptr+addr,new,len(new))
    c.worker(*sys.argv[1:],before_sample=before)
