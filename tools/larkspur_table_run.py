"""Thomas visits Sarah from his original controller walk into the pub."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_table as s, cumin_walk_thomas as t,cumin_walk_sisters as sis,chicory_assist as names
from .remaster import check

ROOT,b,r=s.ROOT,s.b,s.r
START=115530
STATE=t.ROOT/'trial/s115530.bin'
APPROACH=t.tape()[:START]+sis.moves('d18 l52 u69 r14 w5')
NAMES=('Luna','stock','Thomas','I','WWWWWWWW')
EXTRA={6:150,11:210,15:330}


def presses():
    tick=len(APPROACH)
    for page in range(23):
        tick+=160+EXTRA.get(page,0)
        yield tick


def plan(en):
    times=list(presses())
    keys=bytearray(APPROACH)
    keys.extend(bytes([255])*(times[-1]+390-len(keys)))
    shots=[]
    for i in [-1,*(range(23)if en else s.NATIVE)]:
        tick=len(APPROACH)if i<0 else times[i]
        keys[tick:tick+3]=b'\x08'*3
        if i>=0:
            shots.append(tick-25)
    if en:
        shots.append(times[14]+178)
    return bytes(keys),sorted(shots)


def worker(digest,path,settings,name):
    def preload(tick,ptr):
        if tick==START and name!='Luna':
            check(ctypes.string_at(ptr+0xf300,8)==names.encoded(3,'Luna'),'Unexpected keyboard name')
            ctypes.memmove(ptr+0xf300,names.encoded(3,name),8)
    if name=='lamps':
        lamp_worker(digest,path,settings)
    else:
        t.walk.worker(digest,path,settings,before_sample=preload)


def lamp_worker(digest,path,settings):
    # The same control replay, additionally observing native animation frames.
    from unittest.mock import patch
    from pathlib import Path
    lib=t.walk.road.a.library()
    now=None
    def sample(tick,ptr):
        nonlocal now
        now=tick
    class Observe:
        def __getattr__(self,key):
            return getattr(lib,key)
        def retro_set_video_refresh(self,cb):
            @type(cb)
            def collect(ptr,w,height,pitch):
                cb(ptr,w,height,pitch)
                if ptr and 120250<=now<120448:
                    t.walk.road.core.png(Path(f'frame{now+1}.png'),ctypes.string_at(ptr,pitch*height),w,height,pitch,2)
            self.keep=collect
            lib.retro_set_video_refresh(collect)
    with patch.object(ctypes,'CDLL',return_value=Observe()):
        t.walk.worker(digest,path,settings,before_sample=sample)


def capture(folder,cart,name,*,en=True):
    check(r.sha(STATE.read_bytes())=='055d1ad3582810e7738f10e0df6f27d6b6e05fc4369b84d2a287a708290b7cfd','Wrong Thomas table')
    data,shots=plan(en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=START,state=str(STATE.resolve()),shots=[*shots,len(data)],checkpoints=[],ram=[START,*shots],sha=r.sha(data))
    t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),name,
                             module='tools.larkspur_table_run')


def record(folder,cart,*,en=True,workers=2):
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(capture,folder/name,cart,name,en=en)for name in NAMES]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


def paired(root,base,trial):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/name/side,cart,name,en=en)
              for name in NAMES for side,cart,en in [('control',base,False),('trial',trial,True)]]
        for future in jobs:
            future.result()
