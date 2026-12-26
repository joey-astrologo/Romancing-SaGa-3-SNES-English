"""Thomas and Charl, from power-on and from isolated battle reader calls."""
from concurrent.futures import ThreadPoolExecutor
from . import brunnera as b, haworthia_run as h, daphne as x
from .remaster import check

d,r,u=b.d,b.r,h.u
ROOT=b.ROOT/'balanced'
SHA='92985010da8020e060974c9905c3d4b2eecfeec08ad3c42296087e975cfb861c'
SAMPLES=sorted({t+j for t in (154213,156179,161818,162382,162502,162954)
                for j in (*range(-6,7),20,45,80)}|{155470,159088,164900})
UPPER=(*((0,0x3864,0xfd,0x1597,0x105,0,e,10)for e in (0xb3b,0xb44)),
       (0,0x38be,0xfd,0x15a6,0x105,0,0x57d,10))
NAMES=(*((3,0xe00,0xfd,0x1597,0x1305,6,e,8)for e in (0xb3b,0xb44)),
       (3,0x1180,0xfd,0x15a6,0x190b,3,0x57d,8),
       *((2,0xc80,0xfd,a,0x105,4,event,8)for event in (0xb3e,0xb44,0x57d)for a in d.OWNERS))


def prior(upper):
    if upper:
        return (*((0,ptr,0xfd,actor,0x105,0,0xb44,10)for ptr,actor in
                  ((0x3738,0x1597),(0x3738,0x15a6),(0x3864,0x15a6),(0x3864,0x15b5),
                   (0x3792,0x1597),(0x3c92,0x1588),(0x385a,0x1597),(0x3828,0x15a6))),
                *d.v.w.probe.ACTIVE,*d.ACTIVE[:2],*d.v.UPPER)
    return (*((3,ptr,0xfd,actor,origin,width,0x57d,8)for ptr,actor,origin,width in (
               (0x1080,0x15a6,0xe09,7),(0x1080,0x1597,0x1104,7),(0x1080,0x1597,0x1909,7),
               (0x1080,0x15a6,0x1909,7),(0x1080,0x15b5,0xa09,7),(0xc80,0x1597,0x1105,5),
               (0xc80,0x1597,0x120b,5),(0xc80,0x15a6,0x1909,5),(0x1100,0x15a6,0x1909,7),
               (0x1080,0x1597,0xe09,7),(0x1080,0x1597,0x1104,6),(0xc80,0x1597,0x1105,4),
               (0xc80,0x15b5,0x1105,5),(0x1000,0x1597,0x1105,5))),
            *d.ACTIVE[2:],*d.v.LOWER,*x.TARGETS,*d.v.w.probe.q.MATCH[2:],
            *((2,ptr,0xfd,0x153d,0x105,4,0x57d,8)for ptr in (0xc90,0xb80,0x1080,0x1178,0x0b78)))


def cases(upper):
    active=UPPER if upper else NAMES
    previous=prior(upper)
    misses=[]
    for index in ((0,2)if upper else (0,2,3)):
        row=active[index]
        width=(7 if index==0 else 8)if upper else row[5]
        for column,value in ((3,0x15c4),(4,row[4]+2),(5,width+1),(6,0x1b44),(7,8 if upper else 10)):
            misses.append((*row[:column],value,*row[column+1:]))
    if upper:
        misses.append((0,0x3738,0xfd,0x15b5,0x105,0,0xb44,10))
    return (*active,*previous,*misses)


def calls(path,img):
    d.v.w.probe.capture(path/'upper',img,cases(True))
    d.v.w.probe.q.capture(path/'names',img,cases(False))


EARLY=(38975,40775,56335,59305,63575)
RED=tuple(n+j*90 for n in EARLY for j in range(5))
CLIPS=(('mountain',38800,41200),('forest',56200,64000))
COLD=(*h.COLD,*(a for _,a,_ in CLIPS))


def samples(lo,hi):
    return sorted(t+j for t in RED if lo<t<hi for j in (-2,-1,0,1,2,8,22,40,58))


def record(root,base,trial,tape=None,shots=None):
    check(b.apply(base)==trial,'Unrelated image')
    if tape is None:
        tape,shots=b.parent.f.cold_inputs()
    check(tape[153960:165251]==b.parent.f.cold_inputs()[0][153960:165251],'Unrelated controls')
    root.mkdir(parents=True)
    with (root/'test.sfc').open('xb')as out:
        out.write(trial)

    def run(side,img):
        path=root/side
        u.g.capture(path/'cold',img,tape,shots,checkpoints=COLD,ram=shots)
        u.clip(path/'frames',img,path/'cold/s153960.bin',keys=tape,shots=shots,samples=SAMPLES)
        for key,lo,hi in CLIPS:
            u.clip(path/key,img,path/f'cold/s{lo}.bin',stop=hi,keys=tape,shots=(),samples=samples(lo,hi))
        calls(path,img)

    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run,s,img)for s,img in zip(h.SIDES,(base,trial))]
        for job in jobs:
            job.result()
