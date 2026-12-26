"""Capture both display and work memory on the winning button sequence."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
from unittest.mock import patch
import zlib
from . import orchid as q
from .remaster import check

t,m,r=q.t,q.m,q.r
ROOT=q.FINAL
SIDES=('control','trial')
LAST=30977


def worker(digest,path,settings):
    core=t.walk.road.a.library()
    now=0
    video=zlib.compressobj(1)
    memory=zlib.compressobj(1)
    def sample(tick,ptr):
        nonlocal now
        now=tick
        raw=ctypes.string_at(ptr,131072)
        ram.write(memory.compress(raw))
    class Observe:
        def __getattr__(self,name):
            return getattr(core,name)
        def retro_set_video_refresh(self,callback):
            @type(callback)
            def collect(ptr,w,h,pitch):
                callback(ptr,w,h,pitch)
                if ptr and m.LO<now<m.END-1:
                    raw=ctypes.string_at(ptr,pitch*h)
                    pixels=b''.join(raw[y*pitch:y*pitch+2*w]for y in range(h))
                    data=ctypes.string_at(core.retro_get_memory_data(2),131072)
                    def field(a,n=2):
                        return data[a:a+n][::-1].hex()
                    print(now,w,h,r.sha(pixels),r.sha(data[0x2000:0xb000]+data[0xf000:0xf500]),
                          r.sha(data[0x10000:]),field(0x99e),field(0x914),field(0x91b,1),
                          field(0x9aa,3),field(0x97e),field(0x980),field(0x94b,1),file=log)
                    out.write(video.compress(pixels))
            self.keep=collect
            core.retro_set_video_refresh(collect)
    with open('boss.tsv','w')as log,open('screens.z','wb')as out,open('memory.z','wb')as ram,patch.object(ctypes,'CDLL',return_value=Observe()):
        t.walk.worker(digest,path,settings,before_sample=sample)
        out.write(video.flush())
        ram.write(memory.flush())


def capture(d,cart,state,tape):
    path=d.with_suffix('.keys')
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('xb')as f:
        f.write(tape)
    opts=dict(lo=m.LO,state=str(state.resolve()),shots=[22624,22860,len(tape)],ram=[],checkpoints=[],sha=r.sha(tape))
    t.walk.road.g.h._capture(d,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.orchid_run')


def replay(root=ROOT):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for tag,image in zip(SIDES,(q.parent(),(root/'test.sfc').read_bytes())):
            jobs.append(pool.submit(capture,root/'fight'/tag,image,root/tag/'s21790.bin',q.schedule()[0]))
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
