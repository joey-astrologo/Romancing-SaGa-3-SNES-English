"""Paired Sarah field runs and isolated requests for the forest label readers."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import dogrose as d, crocus_sisters_run as sr, jasmine_run as j
from .remaster import check

r=d.r
FINAL=d.ROOT/"balanced"
SIDES=('base','trial')
MOVIES=(('early',56000,65000),('late',80000,82000))
TARGETS=tuple(first+90*i for first in (56594,60764,64013,80423)for i in range(5))
SAMPLE=tuple(sorted(set([t+k for t in TARGETS for k in (-3,1,16,29)]+
                        [t+k for t in (59817,61512,81106)for k in (*range(-6,6),16,46,68)]+
                        [58920,59720,60755,61820,63000,63830,63900,64880,80001,81998])))


def cases(upper):
    first=list(d.ACTIVE[:2]if upper else d.ACTIVE[2:])
    for row in first[:2 if upper else 3]:
        for k,value in ((3,0x15c4),(4,row[4]+2),(5,(2 if upper else row[5])+1),(6,0xb3c),(7,8 if upper else 10)):
            first.append((*row[:k],value,*row[k+1:]))
    if upper:
        first.extend((*d.v.w.probe.ACTIVE,*d.v.UPPER))
        first.extend((0,p,0xfd,actor,0x105,0,0xb44,10)for p,actor in (
            (0x385a,0x1597),(0x379c,0x15a6),(0x358a,0x15a6),(0x34cc,0x15b5),(0x3738,0x1597),(0x2da6,0x153d)))
    else:
        names=d.v.w.probe.q
        first.append((3,0xf00,0xfd,0x1597,0x1105,5,0xb44,8))
        first.extend((*d.v.LOWER,*names.MATCH[2:],*names.others()[-8:]))
    return tuple(first)


def movie(folder,cart,tape,lo,end,state):
    path=folder.with_suffix('.keys')
    data=tape[:end]
    with path.open('xb')as fp:
        fp.write(data)
    settings=dict(lo=lo,state=str(state.resolve()),shots=[end],ram=[],
                  checkpoints=[n for n in SAMPLE if lo<n<end],sha=r.sha(data))
    j.p.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(settings),module='tools.jasmine_run')


def detail(root,side,cart):
    dest=root/side
    keys=sr.approach()
    dest.mkdir()
    source=root/'walk'/side
    for key,lo,end in MOVIES:
        movie(dest/key,cart,keys,lo,end,source/f's{lo}.bin')
    return_clip(dest/'end',cart,source/'s207500.bin')
    d.v.w.probe.capture(dest/'up',cart,cases(True))
    d.v.w.probe.q.capture(dest/'names',cart,cases(False))


def record(root,base,trial,*,walk=True):
    check(d.apply(base)==trial,'Unrelated battle images')
    if walk:
        root.mkdir(parents=True)
        (root/'test.sfc').write_bytes(trial)
    else:
        check((root/'test.sfc').read_bytes()==trial,'Missing trial image')
    def work(side,cart):
        if walk:
            sr.c.capture(root/'walk'/side,cart,sr.approach()+sr.s.moves('w50'),sr.SHOTS,
                         checkpoints=[56000,63000,80000,207500,214505,214674],ram=sr.SHOTS)
        detail(root,side,cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(work,side,cart)for side,cart in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()


def return_clip(path,cart,state):
    keys=sr.approach()[:208050]
    path.parent.mkdir(parents=True,exist_ok=True)
    data=path.with_suffix('.keys')
    with data.open('xb')as writer:
        writer.write(keys)
    config=dict(lo=207500,state=str(state.resolve()),shots=[207633,len(keys)],ram=[],
                checkpoints=[*range(207620,207630),207640,207675,207745,208000],sha=r.sha(keys))
    j.p.t.walk.road.g.h._capture(path,cart,r.sha(cart),str(data.resolve()),json.dumps(config),module='tools.dogrose_run')


if __name__=='__main__':
    import sys
    from unittest.mock import patch
    with patch.object(j.p,'LO',207500),patch.object(j.p,'END',208051):
        j.p.worker(*sys.argv[1:])


def regression(root,base,trial):
    """Reuse the exact Anemone palace tapes. Reboot both for Yarmouth."""
    check(r.sha(base)==d.PARENT and trial==d.apply(base),'Wrong Dogrose pair')
    palace=root/'palace'
    palace.mkdir()
    d.b.j.c.d.run.victory(palace,trial)
    d.b.j.c.d.m.q.q.f.capture(palace/'khalid',trial)
    d.b.s.run.record(root/'yarmouth',base,trial,side_cases=('rush','matador','pierce'),probes=False)
