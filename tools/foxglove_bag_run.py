"""Delphinium dream chest tape with assisted full, capped and successful variants."""
import json
from . import foxglove_bag as t,foxglove_chest_run as v
from .remaster import check

c,r,ROOT=v.c,v.r,t.ROOT/'corrected'
SHA='03b5864d679c7b7a417358d0d9151ea9cdeadaee24b3bf8c22d6f1eefc80d6ca'
START,WARP,SEED,BRANCH=v.START,v.WARP,v.SEED,v.BRANCH
FULL={f'full{role}-{stage}':(role,stage,True)for role in range(8)for stage in range(2)}
KEYS={**v.KEYS,**{k:z for k,z in FULL.items()if z[0]!=1}}
GLOVE={f'{outcome}bf{role}':(role,2,outcome=='full')for role in range(8)for outcome in('cap','full','award')}
IDS=v.IDS


def inputs(key):
    check(key in KEYS or key in GLOVE,'Unknown inventory check')
    tape,shots=v.inputs('full')
    return tape,[140265 if i==140212 else i for i in shots]


def setup(key,tick):
    if tick!=BRANCH:
        return v.setup('full',tick)
    role,stage,full=KEYS[key]if key in KEYS else GLOVE[key]
    changes=v.setup('full'if full else'glove',tick)
    changes[0xf4be]=(b'\1',bytes([role]))
    changes[0xf4b1]=(b'\0',bytes([16*stage]))
    if key.startswith(('stack','cap')):
        changes[0xf33a]=(t.h('ff00'),bytes([IDS[stage],99 if key.startswith('cap')else 1]))
    return changes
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
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.foxglove_bag_run')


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
