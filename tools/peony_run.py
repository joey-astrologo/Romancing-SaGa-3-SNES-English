"""Observe the full throne fight and command corrections without editing RAM."""
import ctypes
from concurrent.futures import ThreadPoolExecutor
import json
from unittest.mock import patch
import zlib
from . import peony as q
from .remaster import check

t,r=q.t,q.r
ROOT=q.FINAL
LO=21790
END=30241
CASES={'win':'','cancel':'b5 w55 a5 w55 a5 w55','pass':'r5 w55 l5 w55','reverse':'u5 w55 d5 w55',
       'target':'a5 w55 b5 w55','back':'b5 w55 b5 w55 a5 w55 a5 w55 a5 w55 a5 w55'}


def tape(case):
    keys=t.victory()[0]
    if case=='win':
        return keys[:END]
    return keys[:22417]+t.t.moves(CASES[case])


def worker(digest,path,settings):
    lib=t.walk.road.a.library()
    tick=0
    def sample(now,ptr):
        nonlocal tick
        tick=now
    video=zlib.compressobj(1)
    class Tap:
        def __getattr__(self,name):
            return getattr(lib,name)
        def retro_set_video_refresh(self,callback):
            @type(callback)
            def collect(ptr,w,h,pitch):
                callback(ptr,w,h,pitch)
                if ptr and LO<tick<END-1:
                    raw=ctypes.string_at(ptr,pitch*h)
                    pixels=b''.join(raw[y*pitch:y*pitch+2*w]for y in range(h))
                    ram=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                    def field(addr,n=2):
                        return ram[addr:addr+n][::-1].hex()
                    print(tick,w,h,r.sha(pixels),r.sha(ram[0x2000:0xb000]+ram[0xf000:0xf500]),
                          r.sha(ram[0x10000:]),field(0x99e),field(0x914),field(0x91b,1),field(0x9aa,3),
                          field(0x97e),field(0x980),field(0x94b,1),file=log)
                    frames.write(video.compress(pixels))
            self.keep=collect
            lib.retro_set_video_refresh(collect)
    with open('boss.tsv','w')as log,open('screens.z','wb')as frames,patch.object(ctypes,'CDLL',return_value=Tap()):
        t.walk.worker(digest,path,settings,before_sample=sample)
        frames.write(video.flush())


def source(tag,root=ROOT):
    return t.ROOT/'victory/trial'if tag=='control'else root/'victory'


def capture(d,cart,case,state):
    keys=tape(case)
    path=d.with_suffix('.keys')
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('xb')as f:
        f.write(keys)
    opts=dict(lo=LO,state=str(state.resolve()),shots=[22416,len(keys)]if case=='win'else[len(keys)],
              ram=[22291,22295,22416],checkpoints=[],sha=r.sha(keys))
    t.walk.road.g.h._capture(d,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.peony_run')


def record(root=ROOT):
    base=q.parent()
    cart=q.build(base)
    check(r.sha(cart)==q.SHA,'Wrong Peony')
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/case/side,img,case,source(side,root)/'s21790.bin')
              for case in CASES for side,img in [('control',base),('trial',cart)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
