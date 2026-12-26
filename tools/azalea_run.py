"""Unassisted route recordings and checkpoint-only last-attacker probes."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
import zlib
from unittest.mock import patch
from . import azalea as a, orchid_run as prior
from .remaster import check

q,r,t=a.q,a.r,a.t
ROOT=a.FINAL
SIDES=('control','trial')
SHA='41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197'
LO=29638
HI=29830
CASES={'mikhail':(0x2380,''),'khalid':(0x2300,''),'katarina':(0x2280,''),
       'wide':(0x2280,'WWWWWWWW'),'short':(0x2280,'I'),'mixed':(0x2280,'Luna'),
       'typed':(0x2280,'Katarina')}


def schedule():
    keys,shots,ram,states=q.schedule()
    return keys,sorted(shots+[29642,29655,29709]),ram+[29644,29714],states+[LO]


def cold(root=ROOT):
    base=a.parent()
    cart=a.build(base)
    check(r.sha(cart)==SHA,'Wrong Azalea')
    root.mkdir(parents=True)
    with (root/'test.sfc').open('xb')as f:
        f.write(cart)
    keys,shots,samples,states=schedule()
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(q.q.f.capture,root/'khalid',cart),
              pool.submit(t.walk.capture,root/'town',cart,t.t.adjusted(cart),t.t.t.LONG_SHOTS,
                          checkpoints=[11824],ram=t.t.t.LONG_SAMPLES)]
        for tag,image in zip(SIDES,(base,cart)):
            jobs.append(pool.submit(t.walk.capture,root/'route'/tag,image,keys,shots,ram=samples,checkpoints=states))
        for job in jobs:
            job.result()
    replay(root)


def replay(root):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(prior.capture,root/'fight'/tag,cart,root/'route'/tag/'s21790.bin',q.schedule()[0])
              for tag,cart in zip(SIDES,(a.parent(),(root/'test.sfc').read_bytes()))]
        for job in jobs:
            job.result()


def worker(digest,path,settings,case):
    owner,name=CASES[case]
    core=t.walk.road.a.library()
    pixels=zlib.compressobj(1)
    ram=zlib.compressobj(1)
    def sample(tick,ptr):
        if tick==LO:
            buf=(ctypes.c_ubyte*131072).from_address(ptr)
            check(buf[0x9b8:0x9ba]==[128,35]and buf[owner]=={0x2280:7,0x2300:4,0x2380:5}[owner],'Wrong actors')
            buf[0x9b8:0x9ba]=owner.to_bytes(2,'little')
            if name:
                buf[0xf300:0xf308]=a.e.encode(name.ljust(8))
        memory.write(ram.compress(ctypes.string_at(ptr,131072)))
    class Observe:
        def __getattr__(self,name):
            return getattr(core,name)
        def retro_set_video_refresh(self,callback):
            @type(callback)
            def collect(ptr,w,h,pitch):
                callback(ptr,w,h,pitch)
                if ptr and w==256 and h==224:
                    raw=ctypes.string_at(ptr,pitch*h)
                    out.write(pixels.compress(b''.join(raw[y*pitch:y*pitch+2*w]for y in range(h))))
            self.keep=collect
            core.retro_set_video_refresh(collect)
    with open('screens.z','wb')as out,open('memory.z','wb')as memory,patch.object(ctypes,'CDLL',return_value=Observe()):
        t.walk.worker(digest,path,settings,before_sample=sample)
        out.write(pixels.flush())
        memory.write(ram.flush())


def capture(folder,cart,state,case):
    path=folder.with_suffix('.keys')
    path.parent.mkdir(exist_ok=True,parents=True)
    tape=q.schedule()[0][:HI]
    with path.open('xb')as f:
        f.write(tape)
    opts=dict(lo=LO,state=str(state.resolve()),shots=[HI],checkpoints=[],ram=[],sha=r.sha(tape))
    t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),case,module='tools.azalea_run')


def probes(root=ROOT,folder='actors',state=None):
    base=a.parent()
    cart=(root/'test.sfc').read_bytes()
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/folder/case/tag,image,state or root/'route'/tag/f's{LO}.bin',case)
              for case in CASES for tag,image in zip(SIDES,(base,cart))]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
