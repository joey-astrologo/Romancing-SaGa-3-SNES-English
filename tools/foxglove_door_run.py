"""Exercise each speaker and both sides of the quest condition at Muse's door."""
import json
from . import foxglove_door as t,foxglove_muse_run as m
from .remaster import check

c,r,ROOT=m.c,m.r,t.ROOT/'paired'
SEED=r.WORK/'pidona-dream/paired/walk/trial'
SHA='014307fffa8be9cd0ca3af9180c5c997091a000e5af80b3280f0b4435fbbcb31'
START,BRANCH=137415,139572
KEYS={'thomas':(1,3),**{f'voice{i}':(i,3)for i in range(8)if i!=1},
      **{f'stage{i}':(1,i)for i in (0,1,2,4)}}


def inputs(key):
    check(key in KEYS,'Unknown door visit')
    role,stage=KEYS[key]
    lo=START if role==1 else BRANCH
    tape=bytearray(m.SEED.with_suffix('.keys').read_bytes()[:139635])
    if stage==4:
        return lo,bytes(tape+b'\xff'*265),[139572,139846]
    tape.extend(b'\xff'*710)
    for tick in (139860,140090):
        tape[tick:tick+3]=bytes([8])*3
    return lo,bytes(tape),([139572]if lo==START else[])+[139810,140055]


def record(root,cart,en,key):
    side='trial'if en else'base'
    folder=root/key/side
    lo,tape,shots=inputs(key)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    seed=SEED if lo==START else root/'thomas'/side
    opts=dict(lo=lo,state=str(seed/f's{lo}.bin'),shots=shots+[len(tape)],
              checkpoints=[BRANCH]if key=='thomas'else[],ram=[lo,*shots],sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.foxglove_door_run')


def paired(root,control,trial,keys=KEYS):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import ctypes,sys
    options=json.loads(sys.argv[3])
    role,stage=KEYS[options['key']]
    def before(tick,ptr):
        if tick==START and stage!=4:
            check(ctypes.string_at(ptr+0xf4c5,1)==b'\x44','Wrong B7')
            ctypes.memmove(ptr+0xf4c5,bytes([64+stage]),1)
        if tick==BRANCH and role!=1:
            check(ctypes.string_at(ptr+0xf4be,1)==b'\x01','Wrong A9')
            ctypes.memmove(ptr+0xf4be,bytes([role]),1)
    c.worker(*sys.argv[1:],before_sample=before)
