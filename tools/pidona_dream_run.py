"""Use the front-door checkpoint for the dream, and a controller walk for the street."""
from . import pidona_dream as g, pidona_story_run as s
c,r=s.c,s.r
ROOT=g.ROOT/'paired'
SHA='4e9d65c1102ab36b5e11baf7633c1f9b33409d4e689030405d958f7653a204ab'
CHECKPOINTS=(137415,138605,138829,139010,139090,139185,139395,139572)


def walk(root,image,english):
    _,tape,shots=s.inputs('walk',True)
    shots=sorted(set(shots+list(CHECKPOINTS)))
    c.capture(root/'walk'/('trial'if english else'base'),image,tape,shots,checkpoints=CHECKPOINTS,ram=shots)

# Six independent continuations of the power-on walk. No flags change here.
NORTH='U139399-139607,R139617-139651,'
STREET={
    'town':(138605,'L138608-138630,U138643-138666',138670,138850,139040),
    'refuge':(139395,NORTH+'U139659-139782,D139790-139800',139807,None,140020),
    'rent':(139395,NORTH+'U139659-139810,R139824-139982,U140000',140015,140243,140460),
    'palace':(139395,'U139399-139700,L139725-139842,U139856-139880,R139890-139909',139926,140082,140270),
    'treasure':(139395,'U139399-139637,D139648',139655,None,139875),
    'neighbor':(139395,'U139399-139465,L139482-139540,U139550-139695,U139791-139904',139944,140186,140440)}
ORDER={k+'-order':k for k in STREET if k!='neighbor'}
CHARL=('join','decline','full')
ALL=('walk','dream',*STREET,*ORDER,*CHARL)


def inputs(key,english):
    if key=='walk':
        _,tape,shots=s.inputs('walk',True)
        return 0,tape,sorted(set(shots+list(CHECKPOINTS)))
    if key=='dream':
        _,tape,_=s.inputs('enter',True)
        data=bytearray(tape)
        start,end=139572,146850
        code='A145600,A145840'
        shots=[139939,140075,141730,142930,143370,144790,145500,145805,146720]
    elif key in CHARL:
        start,end=139572,141340
        data=bytearray(inputs('walk',english)[1][:start])
        code='U139575-139725,U139800-139879,R139890,U139903-139929,A139942'
        shots=[139939,140570]
        if english:
            code+=',A140180,A140395'
            shots.extend([140146,140370])
        code+=',A140700'
        if key!='full':
            if key=='decline':
                code+=',D140836'
            code+=',A140930'
            shots.append(140909)
    else:
        k=ORDER.get(key,key)
        start,code,first,extra,last=STREET[k]
        data=bytearray(inputs('walk',english)[1][:start])
        end=last+165
        shots=[first-4,last-23]
        code+=',A'+str(first)
        if extra and ((key==k and (english or k=='neighbor'))or key=='rent-order'):
            code+=',A'+str(extra)
            shots.append(extra-24)
        code+=',A'+str(last)
    data+=b'\xff'*(end-len(data))
    for task in code.split(','):
        interval=task[1:].split('-')
        a=int(interval[0])
        b=int(interval[1])if len(interval)>1 else a+3
        data[a:b]=bytes(['B...UDLRA'.index(task[0])])*(b-a)
    return start,bytes(data),sorted(shots)


def flags(key):
    if key=='dream':
        return s.flags('enter')
    if key in CHARL:
        data=s.flags('energy')
        if key=='full':
            data.update({a:v for a,v in s.flags('six').items()if a<0xf480})
        return data
    if key in ORDER:
        return {0xf4d1:(0,0x30)}
    return {}


def record(root,image,english=True,key='walk'):
    import json
    if key=='walk':
        return walk(root,image,english)
    lo,tape,shots=inputs(key,english)
    side='trial'if english else'base'
    folder=root/key/side
    state=root/'walk'/side/f's{lo}.bin'
    if not flags(key):
        return c.capture(folder,image,tape,shots,state=state,ram=shots)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,image,r.sha(image),str(path.resolve()),json.dumps(opts),
                        module='tools.pidona_dream_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(english):
        for key in keys:
            record(root,trial if english else control,english,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,json,ctypes
    from .remaster import check
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            for addr,(old,new)in flags(opts['key']).items():
                check(ctypes.string_at(ptr+addr,1)==bytes([old]),f'Wrong flag {addr:04x}')
                ctypes.memmove(ptr+addr,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=before)
