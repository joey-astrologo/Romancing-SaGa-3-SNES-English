"""Cold Gon journey and assisted speech checks for Haworthia."""
from concurrent.futures import ThreadPoolExecutor
from . import haworthia as h
from .remaster import check

c,r,u=h.c,h.r,h.c.d.u
ROOT=h.ROOT/'proof'
SHA='0cb0a8fff1fd94940915ed1c7f2a2ae01485f17de865f06f4a6ce994c078c47d'
SIDES=('control','trial')
ACTIVE=('id','aim','idnext','aimnext','idlast','aimlast')
PREVIOUS=('feint','screw','pierce','piercemap','cross','tomahawk','snake','slash','moon','speed','alarm','other')
CASES=(*ACTIVE,*PREVIOUS,'alias',*(name+tail for name in ('id','aim')for tail in ('actor','bank','map','origin','width')))
TURNS=((154448,154748),(156415,156715),(161367,161953),(162591,163089))
SAMPLES=sorted({t+k for turns in TURNS for t in turns for k in (-12,-8,-6,-4,-3,4,12,52,110)}
               |{154600,155470,156040,157380,161255,162475,163700,164900})
COLD=(28000,*u.AT)
clock=h.v.probe.prior.k


def probes(root,cart):
    root.mkdir(parents=True)
    with (root/'start.mss').open('xb')as fh:
        fh.write((clock.center.CONTROL/'start.mss').read_bytes())
    for key in CASES:
        clock.spell_menu.capture(root/key,cart,script='haworthia.lua',last=11900)


def record(root,base,trial,tape=None,shots=None):
    check(h.apply(base)==trial,'Expected isolated speech pair')
    if tape is None:
        tape,shots=c.f.cold_inputs()
    check(tape[153960:165251]==c.f.cold_inputs()[0][153960:165251],'Different battle controls')
    root.mkdir(parents=True)
    with (root/'test.sfc').open('xb')as fh:
        fh.write(trial)
    def run(side,cart):
        p=root/side
        u.g.capture(p/'cold',cart,tape,shots,checkpoints=COLD,ram=shots)
        u.clip(p/'frames',cart,p/'cold/s153960.bin',keys=tape,shots=shots,samples=SAMPLES)
        probes(p/'calls',cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run,s,b)for s,b in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()
