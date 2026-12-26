"""Power-on to Vanguard. Branches reuse the player's own port or square save state."""
from concurrent.futures import ThreadPoolExecutor
import json

from . import foxglove_vanguard as t,verbascum_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'options'
SHA='509e70fe6aaacab0b8d07f719f0cf612fb7d1525f650f0804b9727650f7ee811'
DOCK,EXIT,SQUARE=27780,28680,28989
WALK=u.voyage(6)+decode('U17 L220 w174 D18 L130 D155 w186 R24 D96 w189')
NORTH='L202 U197 w149 R99 '
PUB='L83 U12 L72 U226 w135 L125 U52 w185 '
SEA='R24 D96 w187 '
MOVES={'608':'D5 L19','609':'L79 U126 w102 D9','60A':'R18 D119',
       '606':'D42 L68 U168 w128 U106 R52 U35 A3 w162 L31 U12 A3 w141 R8',
       '60B':NORTH+'U146 R137','60C':NORTH+'U56 L9',
       '5EC':PUB+'U80 R115 U47 R28 D32 A3 w142 R11 U29',
       '617':PUB+'U67 R70 D90 R17 A3 w152 U16'}
AFLOAT={'60D':SEA+'D13 R61 D9 A3 w133 R16',
        '60E':SEA+'L20 U150 L241 w115 D27 L59 D153 w113 U58'}
CRIME={'603':'608','604':'609','605':'60A','other':'60C'}
BAR=('news','part','banter','back')
EXTRA=('610','611','612','firm','dolphin','murder')
ASSIST=(*CRIME,*AFLOAT,'60F',*EXTRA[1:])
ALL=('walk',*MOVES,*BAR,*ASSIST,'610')
READ=222


def fixture(key):
    if key in CRIME or key=='murder':
        return {0xf4b5:(0,2)}
    if key in AFLOAT:
        return {0xf4b5:(0,10)}
    if key=='firm':
        return {0xf4d6:(0,2)}
    if key=='dolphin':
        return {0xf4b8:(0,1)}
    return {0xf4b7:(0,{'60F':0x30,'611':0x10,'612':0x20}[key])}


def inputs(key,en):
    check(len(WALK)==SQUARE and key in ALL,'Different route')
    if key=='walk':
        return 0,WALK+b'\xff'*29,[21950,25200,DOCK,28191,EXIT,SQUARE]
    lo=EXIT if key in AFLOAT else DOCK if key in ('60F','610','611','612')else SQUARE
    if key in (*BAR,'murder','dolphin'):
        path=PUB+'U65 R64 U98 R62 U53'
    elif key in AFLOAT:
        path=AFLOAT[key]
    elif key in EXTRA[:3]:
        prefix=WALK[:lo]+decode('D54 w10 A3 w219 A3 w219 A3 w219 B3 w151')
        return lo,prefix,[28036,28258,28480]
    elif key=='firm':
        path=MOVES['617']
    elif key=='60F':
        path='D54 w10'
    else:
        path=MOVES[CRIME.get(key,key)]
    prefix=WALK[:lo]+decode(path)
    start=len(prefix)
    pages=3 if key=='60B'else 2 if key in ('609','617','5EC','60E','60F','news','banter','back','murder')else 1
    tape=bytearray(prefix+b'\xff'*(pages*READ+145))
    shots=[]
    for i in range(pages+1):
        if not en and i==1 and key in ('609','60F','60B'):
            continue
        tick=start+READ*i
        tape[tick:tick+3]=bytes([0 if key=='back'and i==1 else 8])*3
        if i:
            shots.append(tick-30)
    if key in ('part','banter','dolphin'):
        for j in range(1 if key=='part'else 2):
            k=start+120+32*j
            tape[k:k+3]=bytes([5])*3
    if key=='firm':
        shots=[]
        tape[start+READ:start+READ+3]=b'\xff'*3
    return lo,bytes(tape),shots


def record(root,cart,en,key):
    folder=root/('trial'if en else'base')/key
    lo,tape,shots=inputs(key,en)
    if key=='walk':
        return c.capture(folder,cart,tape,shots,checkpoints=[DOCK,EXIT,SQUARE],ram=shots)
    state=folder.parent/'walk'/f's{lo}.bin'
    if key not in ASSIST:
        return c.capture(folder,cart,tape,shots,state=state,ram=[lo,*shots])
    path=folder.with_suffix('.keys')
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path),json.dumps(opts),module='tools.foxglove_vanguard_run')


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
