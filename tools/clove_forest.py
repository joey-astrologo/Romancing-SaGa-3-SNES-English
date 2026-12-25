"""Isolate the first change on the Thomas forest tape across four cold runs."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
import zlib

from . import thomas_pidona as th, clove_suite as v
from .remaster import check

c,r=v.c,v.r
ROOT=r.WORK/'clove-forest/runs'
STOP=47001


def variants():
    parent=c.read('no-battle')
    return dict(control=parent,head=v.prior.head_only(parent),full=c.read(),earlier=c.n.settings.source())


def worker(digest):
    lib=th.loanne_gate.a.library()
    keys=th.tape()[:STOP]
    cart=Path.cwd()/'test.sfc'
    check(r.sha(cart.read_bytes())==digest and r.sha(keys)=='dd4bcced16a6a2fe5368d85ef60831ec162e2c68904c6960fe07195aa24360f8','Wrong Thomas inputs')
    stream=zlib.compressobj(1)
    def press(frame,hero):
        tick=frame-1
        raw=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
        def val(addr,n=2):
            return raw[addr:addr+n][::-1].hex()
        if tick>=37000:
            states.write(stream.compress(raw))
        if tick in (19465,19466,19467,36999):
            Path(f'w{tick}.bin').write_bytes(raw)
        print(tick,keys[tick],val(0x914),val(0xd9aa),val(0xd9ac),val(0x9aa,3),val(0x91b,1),
              val(0xf31a),r.sha(raw[0xf000:0xf500]),r.sha(raw[0x2000:0x3000]),r.sha(raw),file=log)
        return None if keys[tick]==255 else keys[tick]
    with open('field.tsv','w') as log,open('states.z','wb') as states,patch.object(th.core,'button',press), \
         patch.dict(th.core.NATURAL,{'field-thomas':{t:f't{t}' for t in (38900,42600,45200,45755,STOP)}}):
        th.core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-thomas')
        states.write(stream.flush())


def capture(path,rom):
    th.loanne_gate.h._capture(path,rom,r.sha(rom),module='tools.clove_forest')


def verify(root=ROOT):
    """Locate the regression in the superseded build with only Impale added."""
    keys=th.tape()[:STOP]
    check(r.sha(keys)=='dd4bcced16a6a2fe5368d85ef60831ec162e2c68904c6960fe07195aa24360f8',
          'Different forest tape')
    for tag,rom in variants().items():
        d=root/tag
        digest=('0822608515275bb0c50775b5def741c2ce15e1715766823aaf7ff0de287f8657' if tag=='full'
                else '786a010cf3da081b134175b0d9e3c569f27a8e188531d78fc66e9f745d6c18ae')
        check((d/'sha256.txt').read_text().strip()==r.sha(rom)
              and r.sha((d/'field.tsv').read_bytes())==digest,'Changed diagnostic '+tag)
    first={}
    with (root/'head/field.tsv').open() as a,(root/'full/field.tsv').open() as b:
        for tick,key in enumerate(keys):
            x,y=next(a).split(),next(b).split()
            check(x[:2]==y[:2]==[str(tick),str(key)],'Changed input')
            for name,i in [('memory',10),('rng',2),('money',7)]:
                if x[i]!=y[i]:
                    first.setdefault(name,tick)
            if tick==19466:
                check(x[5]==y[5]=='fd3256','Expected Scratch')
                old,new=[(root/k/'w19466.bin').read_bytes() for k in ('head','full')]
                check(len(old)==len(new)==131072 and r.sha(old)==x[10] and r.sha(new)==y[10]
                      and [i for i in range(len(old)) if old[i]!=new[i]]==[0x9fa],'Wrong first change')
    check(first==dict(memory=19466,rng=41226,money=45755),'Unexpected forest changes')
    return first


if __name__=='__main__':
    if sys.argv[1]=='--record':
        with v.ThreadPoolExecutor(2) as pool:
            jobs=[pool.submit(capture,ROOT/k,rom) for k,rom in variants().items()]
            for job in jobs:
                job.result()
    else:
        worker(sys.argv[1])
