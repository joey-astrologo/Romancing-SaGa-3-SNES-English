"""Walk from four ports to the local artisan. Allocation fixtures begin only after the walk."""
from concurrent.futures import ThreadPoolExecutor
import json

from . import foxglove_smiths as t,foxglove_stanley_run as u,foxglove_ryblov_run as ry
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'first'
SHA='3624e0d5605aa45803205ea99d2200ddf3e7e81fe0537859eb6346b9726cf947'
WALKS={0x2e:u.WALK[:u.ARRIVE]+decode(u.BAR+'U62 L85 U88 w170 R40 U61 L32 w146 L13 D12 w146 D17 R16'),
       0x710:ry.WALK[:29984]+decode('U128 L54'),
       0x723:u.faros.WALK+decode(u.faros.NORTH+'L85 R102 U43 w176 L7 U78 w160 U71 R68 U52 L87 w160 U16 w24'),
       0x730:ry.u.voyage(2)+decode('D310 w90 R160 w88 D78 L154 D192 w142 L42 D385 w159 L211 D105 w110 '
                                   'D133 R91 U43 w171 U21 R143 U15')}
READ=215


def inputs(n,role=None):
    prefix=WALKS[n]
    start=len(prefix)
    turns=2 if role is None else 10 if n==0x730 else 8
    tape=bytearray(prefix+b'\xff'*(turns*READ+138))
    for i in range(turns+1):
        at=start+READ*i
        tape[at:at+3]=b'\x08'*3
    shots=[start+READ*i-19 for i in range(1,turns+1) if turns!=10 or i not in (3,5)]
    return bytes(tape),shots


def record(root,cart,en,n,role=None):
    out=root/('trial'if en else'base')/f'{n:03X}'
    start=len(WALKS[n])
    tape,shots=inputs(n,role)
    if role is None:
        return c.capture(out/'walk',cart,tape,shots,checkpoints=[start],ram=[*shots])
    path=out/f'hire{role}'
    keys=path.with_suffix('.keys')
    with keys.open('xb')as fp:
        fp.write(tape)
    chk=[start+(3 if n==0x730 else 2)*READ+45]
    opts=dict(lo=start,state=str((out/'walk'/f's{start}.bin').resolve()),shots=shots+[len(tape)],
              ram=[start,*shots],checkpoints=chk,sha=r.sha(tape),role=role)
    c.road.g.h._capture(path,cart,r.sha(cart),str(keys.resolve()),json.dumps(opts),
                        module='tools.foxglove_smiths_run')


def resume(root,cart,en,n):
    # Restore while the caller return address is live in WRAM.
    folder=root/('trial'if en else'base')/f'{n:03X}'
    tape,shots=inputs(n,6)
    mid=len(WALKS[n])+(3 if n==0x730 else 2)*READ+45
    c.capture(folder/'resume',cart,tape,shots[2:],state=folder/'hire6'/f's{mid}.bin',ram=[mid,*shots[2:]])


def paired(root,control,trial,events=tuple(WALKS),roles=(None,*range(8))):
    def side(en):
        for n in events:
            for role in roles:
                record(root,trial if en else control,en,n,role)
                if role==6:
                    resume(root,trial if en else control,en,n)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            for addr,old,new in ((0xf4be,6,opts['role']),(0xf4ca,1,0x11)):
                check(ctypes.string_at(ptr+addr,1)==bytes([old]),f'Wrong fixture at {addr:X}')
                ctypes.memmove(ptr+addr,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=before)
