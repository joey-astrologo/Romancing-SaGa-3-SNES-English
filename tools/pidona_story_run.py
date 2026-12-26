"""Follow Thomas to Muse's house, then exercise later quest stages at that door."""
import ctypes
from functools import lru_cache
import json
import sys
from . import pidona_story as g, cumin_walk as c
from .remaster import check

r=g.r
ROOT=g.ROOT/'paired'
SHA='c4e0de1c62a54564c883dde42c457037e8fd93568ee975402d83294fc7487aed'
DOOR=139572
ROUTE=('L137420-137670,U137690-137724,L137748-137770,D137780-138000,L138008-138120,'
       'U138130-138390,L138410-138560,D138610-138827,L138830-139010,D139020-139084,'
       'L139092-139385,R139399-139417,D139429-139495,L139505-139556')
CHILDREN=('mitch','wake','pain','energy','smile','better')
HEROES=tuple(f'role{n}'for n in range(8))
ALL=('walk',*CHILDREN,'rest',*HEROES,'wait','remain','five','six','enter')


def plan(key,english):
    check(key in ALL,'No such route')
    if key=='enter':
        code,end,shots=plan('role1',english)
        return code.replace('A142970','A143170'),145500,shots[:-2]+[143150,143370,143780,144470]
    code=ROUTE+',U139575-139725'
    if key=='walk':
        return code+',A139960,A140180',140400,[123432,131820,137415,137870,138605,139185,139572,139924,140302]
    code+=',U139800-139879'
    if key in CHILDREN:
        i=CHILDREN.index(key)%3
        if i==0:
            return (code+',L139891-139986,L140001-140032,U140048-140170,R140185,U140209,A140221,A140400',
                    140570,[140218,140372])
        if i==1:
            return code+',L139891-139986,L140001-140015,U140025-140102,A140155,A140400',140555,[140150,140360]
        return code+',L139891-139977,U139997-140079,A140092,A140261',140422,[140090,140248]
    code+=',R139890,U139903-139929,A139942'
    if key=='rest':
        return code+',A140140',140270,[139939,140100]
    shots=[139939,140075,140275,140475,140675,140860,141075,141242,141450,141660]
    code+=','+','.join('A'+str(t)for t in (*range(140100,141301,200),141500))
    if key!='remain':
        code+=',D141680'
        if key=='wait':
            code+=',D141710'
        shots.append(141730)
    code+=',A141735'
    if key in ('wait','remain'):
        return code,141956,shots
    shots.append(141940)
    if english and key in ('role1','five','six'):
        code+=',A142000'
        shots.append(142200)
    shots.extend((142467,142700,142930))
    code+=',A142240,A142510,A142750'
    if key in ('five','six'):
        if english:
            code+=',A142970'
            shots.append(143175)
        return code+',A143230',143500,shots
    return code+',A142970',143730,shots+[143170,143580]


@lru_cache(maxsize=1)
def thomas():
    return c.thomas()


def inputs(key,english):
    code,end,shots=plan(key,english)
    tape=bytearray(thomas())
    check(len(tape)==137415,'Different Thomas opening')
    tape.extend(b'\xff'*(end-len(tape)))
    for task in code.split(','):
        interval=task[1:].split('-')
        start=int(interval[0])
        stop=int(interval[1])if len(interval)>1 else start+3
        tape[start:stop]=bytes(['B...UDLRA'.index(task[0])])*(stop-start)
    return 0 if key=='walk'else DOOR,bytes(tape),shots


def flags(key):
    if key=='walk':
        return {}
    stage=13 if key in CHILDREN[3:]else 8 if key=='rest'else 9
    data={0xf4c4:(0,1),0xf4c5:(0x44,0x40+stage),0xf489:(1,3)}
    if key in HEROES:
        data[0xf4be]=(1,HEROES.index(key))
    if key in ('five','six'):
        size=5 if key=='five'else 6
        data[0xf319]=(1,size)
        for j,slot in enumerate((1,2,4,5,6)[:size-1],1):
            for k in (0,1):
                data[0xf000+128*j+k]=(0,slot)
    return data


def record(root,cart,english=True,key='walk'):
    lo,tape,shots=inputs(key,english)
    side='trial'if english else'base'
    folder=root/key/side
    if not lo:
        c.capture(folder,cart,tape,shots,checkpoints=[DOOR],ram=shots)
        return
    state=root/'walk'/side/f's{DOOR}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.pidona_story_run')


if __name__=='__main__':
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            for addr,(old,new)in flags(opts['key']).items():
                check(ctypes.string_at(ptr+addr,1)==bytes([old]),f'Wrong flag {addr:04x}')
                ctypes.memmove(ptr+addr,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=before)


def paired(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    def side(english):
        for key in ALL:
            record(root,trial if english else control,english,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))
