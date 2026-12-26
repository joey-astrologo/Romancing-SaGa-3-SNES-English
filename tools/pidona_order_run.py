"""Two cold routes and their room, disposition and actor variants."""
import ctypes
import json
import sys
from . import pidona_order as o, pidona_workshop_run as u
from .remaster import check

r,c=o.r,u.c
ROOT=o.ROOT/'paired'
SHA='b65b7f79695837f9d88a29510a21e4d435020130cc31b5a2b59f6dc465dde523'
CHECKS={'cain':(27820,),'order':(25670,27866,28320,28673)}
NORA=('nora','spear','recruit','weapon','armor','nothing')
REPLY={f'reply{i}':i for i in range(8)}
ORDER={**{f'black{i}':i for i in range(8)},'herman':6}
ALL=(*CHECKS,'west','east','sign',*NORA,*REPLY,*ORDER)
HALL='L26581-26826,L26831-26995,U27006-27158,R27184-27230,U27238-27291'
STAIR='U27436-27515,A27529,A27669,U27693-27732,L27740-27860,U27868-27908'
PRIEST='D28675-28680,A28687,A28850,A29000,A29170'
COLD=','.join((HALL,STAIR,'U28066-28480,R28540-28575,U28586-28627,L28640-28665',PRIEST))


def inputs(key,english):
    lo,end,parent=0,29400,'order'
    shots=[27236,27496,27631,27866,28040,28324,28673,28820,28987,29155,29370]
    code=COLD
    if key=='cain':
        end,parent=34000,'cain'
        code='L32808-32818,A32829,A33020,A33200,A33400,A33600'
        if english:
            code=code.replace('33200','33210')
        shots=[32825,32988,33166,33380,33570,33788]
    elif key in NORA:
        lo,end,parent=27820,28806,'cain'
        code=('L27820-27829,D28033-28110,U28121-28218,L28223-28272,U28285-28380,'
              'D28385-28401,L28408-28482,U28500-28524,A28536,A28704')
        shots=[28284,28534,28696]
        if key in NORA[2:]:
            end=29168
            for n in range(NORA.index(key)-2):
                code+=',D'+str(28792+n*25)
            code+=',A28904'
            shots.extend((28896,29040))
    elif key in ('west','east'):
        lo=28320
        code=('L'if key=='west'else'R')+'28325-28457,U28480-28550,U28760-28898,'
        if key=='west':
            code+='L28905-28929,U28932-28949,A28958,A29150'
            end,shots=29230,[28954,29130]
            if english:
                code+=',A29070'
                shots.insert(1,29055)
        else:
            code+=('L28908-28913,A28925,A29150,R29175-29212,U29220-29305,'
                   'L29312-29358,R29367-29383,D29391-29415,L29424-29430,A29445,A29580')
            end,shots=29700,[29125,29560]
    elif key=='sign':
        lo,end,shots=25670,27600,[26985,27236,27490]
        code=HALL+',A27410,A27530'
    elif key in REPLY:
        lo,end,shots=28673,29700,[29155,29370]
        code=PRIEST+',A29600'
        if english:
            code+=',A29400'
            shots.append(29585)
    elif key in ORDER:
        lo,end=27866,33200
        shout=(29295,29292,29289,29299,29291,29291,29291,29291)[ORDER[key]]
        taps=[28900,29100]+([shout,29545,29700,29900,30000,30100,30300,30500,30600,30900]
                             if english else list(range(29300,31000,200)))
        if key=='black0'and not english:
            taps[2]=29301
        if key in ('black0','black2'):
            taps[-1]=30899
        code='U27868-27908,'+','.join('A'+str(x)for x in taps)
        shots=[28045,28860,29060,29250,29360,29535,29660,29870,30085,30267,30467,30680,30867,31100]
        if english:
            shots.extend((29988,30585))
        elif key=='black6':
            shots.append(29490)
    else:
        check(key=='order','Unknown visit')
    data=bytearray(inputs(parent,english)[1][:lo]if lo else u.inputs()[1][:(32780 if key=='cain'else 26544)])
    data.extend(bytes([255])*(end-len(data)))
    if key=='sign':
        data[:26544]=inputs('order',english)[1][:26544]
    for task in code.split(','):
        vals=task[1:].split('-')
        a=int(vals[0])
        b=int(vals[1])if len(vals)>1 else a+3
        data[a:b]=bytes(['B...UDLRA'.index(task[0])])*(b-a)
    return lo,bytes(data),sorted(shots),parent


def flags(key):
    if key in REPLY:
        return [(0xf4c4,0,3),(0xf4be,6,REPLY[key])]
    if key in ORDER:
        pirate=(0xf48d,0,0xa0)if key=='herman'else(0xf48f,0x10,0xa0)
        return [(0xf4d1,0,0x10),pirate,(0xf4be,6,ORDER[key])]
    if key in NORA:
        changes=[(0xf4ca,1,0x31)]
        if key=='spear':
            changes.append((0xf4d1,0,0xf0))
        elif key!='nora':
            changes.append((0xf4d5,0,3))
        return changes
    if key=='sign':
        return [(0xf4d1,0,0x30)]
    return []


def record(root,cart,english=True,key='order'):
    lo,tape,shots,parent=inputs(key,english)
    side='trial'if english else'base'
    folder=root/key/side
    state=root/parent/side/f's{lo}.bin'if lo else None
    if not flags(key):
        c.capture(folder,cart,tape,shots,state=state,checkpoints=CHECKS.get(key,()),ram=shots)
        return
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.pidona_order_run')


if __name__=='__main__':
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            for addr,old,new in flags(opts['key']):
                check(ctypes.string_at(ptr+addr,1)==bytes([old]),f'Wrong flag {addr:04x}')
                ctypes.memmove(ptr+addr,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=before)
