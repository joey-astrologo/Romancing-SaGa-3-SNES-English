"""Replay the original Dream chest after a controlled doorway substitution."""
import json
from . import foxglove_chest as t,foxglove_muse_run as m
from .remaster import check

c,r,ROOT=m.c,m.r,t.ROOT/'paired'
SHA='066be4e937459ad946818bddea29cde552ada23ba64cd452ec0734209d9c136b'
START,WARP,SEED=m.START,m.WARP,m.SEED
BRANCH=140150
KEYS={f'{role}-{n}':(i,n,False)for i,role in enumerate(t.ROLES)for n in (0,1)}
KEYS.update(glove=(1,2,False),full=(1,0,True),fullgem=(1,1,True),fullglove=(1,2,True),
            stack=(1,0,False),stackgem=(1,1,False),cap=(1,0,False),capgem=(1,1,False))
IDS=(0xef,0xdf,0xbf)


def inputs(key):
    check(key in KEYS,'Unknown chest')
    tape=bytearray(SEED.with_suffix('.keys').read_bytes()[:START]+b'\xff'*(140600-START))
    for tick,length,button in ((START+3,150,4),(139940,98,4),(140038,122,6),(140160,3,8),(140410,3,8),(140430,32,7)):
        tape[tick:tick+length]=bytes([button])*length
    return bytes(tape),[139940,BRANCH,140212,140360,140490]


def setup(key,tick):
    if tick==START:
        return m.setup('dream1',tick)
    if tick==WARP:
        return {0x28:(t.h('850df8'),t.h('98fefc'))}
    if tick==BRANCH:
        role,stage,full=KEYS[key]
        changes={0xf4be:(b'\1',bytes([role])),0xf4b1:(b'\0',bytes([16*stage]))}
        if full:
            changes[0xf33a]=(t.h('ff00')*24,bytes(v for n in range(0x31,0x49)for v in (n,1)))
        if key.startswith(('stack','cap')):
            changes[0xf33a]=(t.h('ff00'),bytes([IDS[stage],99 if key.startswith('cap')else 1]))
        return changes
    return {}


def record(root,cart,en,key):
    side='trial'if en else'base'
    folder=root/key/side
    tape,shots=inputs(key)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    ram=[START,WARP-1,WARP,BRANCH-1,*shots,140163,140167,140170,140410,140425]
    opts=dict(lo=START,state=str(SEED/f's{START}.bin'),shots=shots+[len(tape)],checkpoints=[],ram=ram,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.foxglove_chest_run')


def paired(root,control,trial,keys=KEYS):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    key=json.loads(sys.argv[3])['key']
    def before(tick,ptr):
        for addr,(old,new)in setup(key,tick).items():
            check(len(old)==len(new)and ctypes.string_at(ptr+addr,len(old))==old,
                  'Wrong initial value '+hex(addr))
            ctypes.memmove(ptr+addr,new,len(new))
    c.worker(*sys.argv[1:],before_sample=before)
