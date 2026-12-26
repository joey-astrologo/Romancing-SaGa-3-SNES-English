"""The Zweig animal buyer. Controller visit and assisted negotiation stages."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import zweig_offer as live,zweig_streets_run as u
from .remaster import check

t,c,r,decode=live.u,u.c,u.r,u.decode
ROOT=t.ROOT/'verified'
DOOR=29380
TAPE=u.STREET+decode('U138 L87 U89 w170 U49 R25 U132 L105 D43 w6 A3 w3 U87 w3')
CASES={'rumor':(0,7,''),'already':(0x11,7,''),'no':(0x10,7,'n'),'back':(0x10,7,'b'),
       'sale':(0x10,7,'s'),'short':(0x10,0,'s'),'hard':(0x10,15,'hs'),'empty':(0x12,7,'n'),
       'once':(0x10,7,'hs'),'twice':(0x30,7,'hhs'),'quit':(0xf0,7,'hhhh')}
CASES.update({f'count{i}':(16*i,7,'hhhs')for i in range(1,16)})


def inputs(key):
    check(len(TAPE)==DOOR,'Wrong walk')
    if key=='walk':
        return TAPE+bytes([255])*15,[21950,27780,28440,29047]
    value,stage,actions=CASES[key]
    intro=TAPE+decode('w3 A3 w197')
    if not actions:
        return intro+decode('A3 w141'),[29540]
    tape=intro+decode('A3 w197 A3 w197 A3 w197')
    shots=[29540,29740]
    for i,choice in enumerate(actions):
        at=len(tape)
        shots.append(at-43)
        arrow='D'if choice=='h'and(i or stage!=15)else'U'if choice=='n'else'w'
        tape=tape[:-110]+decode(arrow+'3 w107 '+('B'if choice=='b'else'A')+'3 w197')
        if choice=='h':
            shots.append(at+157)
            if i<3:
                tape+=decode('A3 w197 A3 w197')
    if actions[-1]=='s':
        shots.append(len(tape)+157)
        tape+=decode('A3 w197 A3 w130')
    elif actions[-1]=='h':
        tape+=decode('A3 w130')
    return tape,shots


def setup(key):
    value,stage,_=CASES[key]
    return {addr:(original,new)for addr,original,new in ((0xf4ab,0,value),(0xf4c6,112,stage<<4))if original!=new}


def record(side,cart,key):
    tape,shots=inputs(key)
    path=side/key
    if key=='walk':
        return c.capture(path,cart,tape,shots,checkpoints=[DOOR],ram=shots)
    state=side/'walk'/f's{DOOR}.bin'
    file=path.with_suffix('.keys')
    with file.open('xb')as out:
        out.write(tape)
    opts=dict(lo=DOOR,state=str(state.resolve()),shots=shots+[len(tape)],ram=[DOOR,*shots],checkpoints=[],sha=r.sha(tape),key=key)
    c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),module='tools.zweig_buyer_run')


def paired(root,control,image):
    def one(side,cart):
        for key in ('walk',*CASES):
            record(side,cart,key)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(one,root/label,cart)for label,cart in [('base',control),('trial',image)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys,ctypes
    config=json.loads(sys.argv[3])
    def apply(tick,ptr):
        if tick==DOOR:
            for addr,(old,new)in setup(config['key']).items():
                check(ctypes.string_at(ptr+addr,1)==bytes([old]),'Wrong buyer stage')
                ctypes.memmove(ptr+addr,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=apply)
