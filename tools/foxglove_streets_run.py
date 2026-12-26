"""Katarina and Tatyana talk to four residents in central Pidona."""
import json
from functools import lru_cache
from . import foxglove_streets as t, foxglove_town_run as prev
from .remaster import check

c,r,ROOT=prev.c,t.r,t.ROOT/'paired'
SHA='d9c0ec282fd11da14892c633dfe7a4f0f8ad1d1a37e7a566a1165eeeaa0dd865'
START=26300
PATH={0x539:'L179 U60',0x535:'D530',0x536:'D473 .49 U4',0x537:'D574 R30 U4'}
ENTRY={0x539:26820,0x535:27110,0x536:27106,0x537:27188}
ALL=tuple((n,False)for n in PATH)+tuple((n,True)for n in t.ROUTES)


def label(n,late):
    return f'{n:03x}'+('-late'if late else'')


@lru_cache(maxsize=1)
def prefix():
    return prev.inputs('west',True)[1][:START]


def inputs(n,late,en):
    check((n,late)in ALL,'No visitor')
    tape=bytearray(prefix())
    route=('.7 U237 .37 'if n==0x539 else'.7 U237 .36 ')+PATH[n]
    for item in route.split():
        tape.extend(bytes([255 if item.startswith('.')else'B...UDLRA'.index(item[0])])*int(item[1:]))
    at=len(tape)
    check(at==ENTRY[n],'Unexpected arrival')
    two=not late and n in (0x535,0x539)
    wait=300 if two else 180
    tape.extend(b'\xff'*(wait+120))
    tape[at:at+3]=bytes([8])*3
    tape[at+wait:at+wait+3]=bytes([8])*3
    shots=[at+wait-18]
    if two and en:
        tape[at+150:at+153]=bytes([8])*3
        shots.insert(0,at+132)
    if n==0x539:
        shots.insert(0,START)
    return 0 if n==0x539 else START,bytes(tape),shots


def record(root,cart,en,key):
    n,late=key
    side='trial'if en else'base'
    folder=root/label(*key)/side
    lo,tape,shots=inputs(n,late,en)
    seed=root/'539'/side/f's{START}.bin'if lo else None
    if not late:
        return c.capture(folder,cart,tape,shots,state=seed,checkpoints=[]if lo else[START],ram=shots)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(seed.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape))
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_streets_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    def before(tick,ptr):
        if tick==START:
            check(ctypes.string_at(ptr+0xf4d1,1)==bytes(1),'Changed CE')
            ctypes.memmove(ptr+0xf4d1,b'\x30',1)
    c.worker(*sys.argv[1:],before_sample=before)
