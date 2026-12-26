"""Replay Thomas's unaltered opening, then exercise the party branches separately."""
import json
from . import foxglove as g, pidona_story_run as s
from .remaster import check

r,c,h=g.r,s.c,g.h
ROOT=g.ROOT/'paired'
SHA='5f79af5574e86449f87535e6cae567b24ee3441be07ba3817dbcfd2b9a154b41'
START=146100
ALL=('walk','slow',*(f'{size}{i}'for size in ('room','full')for i in range(8)if (size,i)!=('room',1)))
PAGES=(146320,146540,146760,146980,147200,147420,147640,147860,
       148080,148300,148520,148740,148960,149400,149620,149840)


def at(key,t):
    if key=='slow'and t>=147420:
        return t+150
    if key.startswith('full')and t>=147640:
        return t+220
    return t


def inputs(key):
    check(key in ALL,'Unknown cellar branch')
    end=at(key,150155)
    data=bytearray(s.inputs('walk',True)[1][:139960]+b'\xff'*(end-139960))
    for t in range(139960,149861,220):
        i=at(key,t)
        data[i:i+3]=b'\x08'*3
    if key.startswith('full'):
        data[147660:147663]=b'\x08'*3
    shots=[at(key,t)for t in PAGES]
    if key=='walk':
        shots[:0]=[37000,139572,140160]
    elif key.startswith('full'):
        shots.append(147640)
    return (0 if key=='walk'else START),bytes(data),sorted(shots)


def edits(key):
    if key in ('walk','slow'):
        return {}
    out={0xf4be:(b'\x01',bytes([int(key[-1])]))}
    if key.startswith('full'):
        out[0xf319]=b'\x01',b'\x06'
        for i,member in enumerate((1,2,4,5,6),1):
            out[0xf000+128*i]=bytes(2),bytes([member])*2
    return out


def record(root,image,english=True,key='walk'):
    lo,tape,shots=inputs(key)
    side='trial'if english else'base'
    folder=root/key/side
    ram=sorted([*shots,at(key,150060)])
    if not lo:
        return c.capture(folder,image,tape,shots,checkpoints=[139572,START,150060],ram=ram+[START])
    state=root/'walk'/side/f's{lo}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=ram,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,image,r.sha(image),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(english):
        for key in keys:
            record(root,trial if english else control,english,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==START:
            for a,(old,new)in edits(opts['key']).items():
                check(ctypes.string_at(ptr+a,len(old))==old and len(old)==len(new),f'Wrong bytes at {a:04X}')
                ctypes.memmove(ptr+a,new,len(new))
    c.worker(*sys.argv[1:],before_sample=before)
