"""A controller walk to the artisan, its branch to Thomas and alternate quest states."""
import json
from functools import lru_cache
from . import foxglove_craft as t, foxglove_follow_run as voices, foxglove_town_run as street
from .remaster import check

ROOT,r,c=t.ROOT,t.r,voices.c
SHA='75f788e9c22a5e419490b5d35b191a1900f0c38c5a15bef7746c93603422985e'
CRAFT='R304 U403 .147 U80 R20 U88 R115 U26 R95 .152 D56 L339 R12 D135 .14 L54 D24 L16'
GUEST=('L82 U115 .159 A3 .143 A3 .142 A3 .141 A3 .143 A3 .141 A3 .142 '
       'U90 R28 U95 L16 U110 .131 U32 L235 U110 .120 U102 R17 U38 L33')
HIRE=tuple('hire'+str(i)for i in range(8))
BUSY=tuple('busy'+str(i)for i in (0,2,3,4,5,7))
MENU=('yes0','yes2','yes6','yes7','no6','wide2','wide0','tiny7','six6')
ALL=('craft','guest',*HIRE,*BUSY,*MENU)
SWITCH={'craft':28364,'guest':28683}


def parent(key):
    return 'craft'if key in ('craft',*HIRE)else'guest'


def setup(key):
    if key in SWITCH:
        return {}
    i=int(key[-1])
    if key in HIRE:
        return {0xf4be:(b'\x06',bytes([i])),0xf4ca:(b'\x01',b'\x11')}
    name='WWWWWWWW'if key.startswith('wide')else'I'if key.startswith('tiny')else'stock'
    current=voices.setup('6stock')
    out={a:(current[a][1],data)for a,(_,data)in voices.setup(str(i)+name).items()}
    if key in MENU:
        out[0xf4c5]=(b'\0',b'\x08')
        if key=='six6':
            out[0xf319]=(b'\x02',b'\x06')
            for j,member in enumerate((1,2,4,5),2):
                out[0xf000+128*j]=(bytes(2),bytes([member])*2)
    return out


@lru_cache(maxsize=1)
def prefix():
    return street.inputs('west',True)[1][:26300]


def inputs(key,en):
    check(key in ALL,'Unknown workshop visit')
    case=parent(key)
    lo=0 if key=='craft'else 26300 if key=='guest'else SWITCH[case]
    data=bytearray(prefix())
    for item in (CRAFT if case=='craft'else GUEST).split():
        data.extend(bytes([255 if item.startswith('.')else'B...UDLRA'.index(item[0])])*int(item[1:]))
    start=len(data)
    check(start==(28380 if case=='craft'else 28683),'Changed walk')
    count=3 if key=="craft"else 2
    if key in HIRE:
        count=9
    if key=='guest'or key in ('busy2','busy7'):
        count=3
    if key in MENU and key!='six6':
        count=4
    end=start+160*(count-1)+(170 if key in HIRE else 100)
    data.extend(b'\xff'*(end-start))
    shots=[]
    for i in range(count):
        tick=start+160*i
        if key=='busy2'and en and i==1:
            tick-=10
        data[tick:tick+3]=b'\x08'*3
        if i and not(key in MENU and i==3):
            shots.append(tick-18)
    if key=='no6':
        data[28928:28931]=b'\x05'*3
    if key=='craft':
        shots[:0]=[26300,28364]
    if key=='guest':
        shots[:0]=[28373,28654]
    return lo,bytes(data),shots


def record(root,cart,en=True,key='craft'):
    side='trial'if en else'base'
    folder=root/key/side
    lo,tape,shots=inputs(key,en)
    prev=root/('craft'if key=='guest'else parent(key))/side
    state=prev/f's{lo}.bin'if lo else None
    if key in SWITCH:
        return c.capture(folder,cart,tape,shots,state=state,checkpoints=[26300,28364]if not lo else[28683],ram=shots)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_craft_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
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
            for addr,(old,new)in setup(opts['key']).items():
                check(ctypes.string_at(ptr+addr,len(old))==old and len(old)==len(new),f'Wrong load {addr:04X}')
                ctypes.memmove(ptr+addr,new,len(new))
    c.worker(*sys.argv[1:],before_sample=before)
