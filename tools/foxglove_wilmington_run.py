"""Wilmington street, inn and the locked company offices."""
from concurrent.futures import ThreadPoolExecutor
import json

from . import foxglove_wilmington as t,foxglove_smiths_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'aligned'
SHA='2524185283e537491cce2e47da7c3b1cdef6db9d08a28770c709177558ca999e'
INN,SQUARE,DOOR=30006,30417,32204
WALK=u.WALKS[0x730][:INN]+decode('D121 L178 w112 D25 L75 U49 A3 w188 L130 D126 w110 R41 U176 w153 '
                                 'U43 L121 U53 w162 R64 U92 w176')
OFFICE='L32 U29 w156 U57 L97 U160 w176 L24 U51'
MEET=DOOR+len(decode(OFFICE))
STREET={'72C':(SQUARE,'D28 L11'),'72D':(INN,'D133 R91 U43 w171 U50 R139 U12 w166 D16 R14'),
        '72E':(SQUARE,'D25 L75 U49 w19 L4'),'72F':(DOOR,'L87 D25 w139 L10 w159 L8')}
TRADES=('ineligible','trading','hire','busy','goodbye','back','closed','dophore','reject','league','refuse')
ALL=('walk',*STREET,'locked','agent',*TRADES)


def fixture(key):
    if key=='agent':
        return {0xf4d6:(0,2)}
    state=4 if key in ('league','refuse','ineligible')else 5 if key=='closed'else 2
    changes={0xf4d8:(0,state<<4)}
    if key in ('league','refuse'):
        changes[0xf4b0]=(0,0x10)
    if key=='busy':
        changes[0xf319]=(2,6)
    if key=='trading':
        changes[0xf4d6]=(0,2)
    return changes


READ=216


def inputs(key,en):
    if key=='walk':
        check(len(WALK)==DOOR and MEET==32986,'Changed walk')
        return 0,WALK+bytes([255])*29,[21950,25200,27780,29580,INN,SQUARE,31493,DOOR]
    if key in STREET or key=='agent':
        lo,path=STREET['72F' if key=='agent' else key]
        steps=2 if key=='72C'else 1
    elif key=='locked':
        lo,path=DOOR,'L32 U29 w156 U57 L97 U74 w145'
        steps=1
    else:
        lo,path=DOOR,OFFICE
        steps=3 if key=='busy'else 2
        if key in ('dophore','reject','league','refuse'):
            steps=3+(7 if key in ('dophore','reject')else 4)+int(key in ('reject','refuse'))
    prefix=WALK[:lo]+decode(path)
    at=len(prefix)
    tape=bytearray(prefix+b'\xff'*(steps*READ+139))
    shots=[]
    for i in range(steps+1):
        if not en and (key=='72C'and i==1 or key in ('league','refuse')and i==5 or key in ('dophore','reject')and i==7):
            continue
        tick=at+i*READ
        tape[tick:tick+3]=b'\x08'*3
        if i:
            shots.append(tick-20)
    if key in TRADES:
        if key not in ('hire','busy','closed','back'):
            for extra in (0,32)if key=='goodbye'else(0,):
                k=at+READ+103+extra
                tape[k:k+3]=b'\x05'*3
        if key=='closed':
            k=at+READ+103
            tape[k:k+3]=b'\x05'*3
        if key=='back':
            k=at+2*READ
            tape[k:k+3]=bytes(3)
        if key in ('reject','refuse'):
            k=at+READ*(steps-2)+98
            tape[k:k+3]=b'\x05'*3
    return lo,bytes(tape),shots


def record(root,cart,en,key):
    folder=root/('trial'if en else'base')/key
    lo,tape,shots=inputs(key,en)
    if key=='walk':
        return c.capture(folder,cart,tape,shots,checkpoints=[INN,SQUARE,DOOR],ram=shots)
    state=folder.parent/'walk'/f's{lo}.bin'
    if key in STREET or key=='locked':
        return c.capture(folder,cart,tape,shots,state=state,ram=[lo,*shots])
    path=folder.with_suffix('.keys')
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path),json.dumps(opts),module='tools.foxglove_wilmington_run')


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
