"""Power-on Pidona household and assisted branches with the automatic army scene."""
import ctypes
import json
import sys
from unittest.mock import patch
from . import pidona_house as o, pidona_clue as clue, cumin_walk as c, freesia_run as f
from .remaster import check

r=o.r
ROOT=o.ROOT/'paired'
SHA='0fff885da565899a0aee8e06efa92779a74db7016adb683bc988fe214963751c'
LO=29232
FLAGS={
    'guest':{0xf483:10,0xf4c5:8},
    'fullbright':{0xf483:12,0xf4c5:8},
    'welcome':{0xf483:12,0xf4c5:8,0xf4d8:0xf0},
    'done':{0xf483:10,0xf4c5:8,0xf48d:10},
    'decline':{0xf483:12},
    'history':{0xf483:12},
}
ALL=('relative',*FLAGS)
WAR=(31110,31500,31950,32950,33384,33900)


def inputs(key,english):
    end=29670
    pressed=[29237,29400]
    shots=[29385]
    if key in ('guest','fullbright'):
        if english:
            pressed[-1]+=12 if key=='guest'else 6
        pressed.append(29570)
        shots.append(29550)
    elif key in ('history','decline'):
        end=36000 if key=='history'else 30300
        pressed.extend([29570,29740,29900])
        shots.extend([29550,29725,29881])
        if key=='history':
            pressed.extend((30060,30220,30380,30551,30860,*range(34400,35601,200)))
            shots.extend([30042,30200,30360,30520,30840,*WAR,34390,34584,34784,34984,35184,35384,35584])
            if not english:
                pressed.append(30700)
                shots.append(30685)
        else:
            pressed.append(30180)
            shots.append(30168)
            if not english:
                pressed.append(30060)
                shots.append(30045)
    else:
        check(key in ('relative','done','welcome'),'Unknown household route')
    if key=='relative':
        shots.extend([25200,27240,28181,28375,28580,29050,29232])
    data=bytearray(f.route(True)[:25200])
    for n in range(25201,29001):
        val=clue.keys(n,None,'cold')
        data.append(255 if val is None else val)
    data.extend(bytes([255])*(end-len(data)))
    data[29010:29127]=bytes([4])*117
    data[29143:29220]=bytes([6])*77
    if key=='decline':
        data[29812:29815]=bytes([5])*3
    for n in pressed:
        data[n:n+3]=bytes([8])*3
    return LO if key in FLAGS else 0,bytes(data),sorted(shots)


def record(root,image,english=True,key='relative'):
    lo,tape,shots=inputs(key,english)
    label='trial'if english else'base'
    folder=root/key/label
    if not lo:
        c.capture(folder,image,tape,shots,checkpoints=[LO],ram=shots)
        return
    state=root/'relative'/label/f's{LO}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as dst:
        dst.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots+([30954,30955,30956]if key=='history'else []),
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,image,r.sha(image),str(path.resolve()),json.dumps(opts),
                        module='tools.pidona_house_run')


def worker(digest,path,settings):
    key=json.loads(settings)['key']
    now=0
    def before(tick,ptr):
        nonlocal now
        now=tick+1
        if tick==LO:
            for addr,value in FLAGS[key].items():
                check(ctypes.string_at(ptr+addr,1)==b'\x00','Changed starting disposition')
                ctypes.memmove(ptr+addr,bytes([value]),1)
    if key!='history':
        return c.worker(digest,path,settings,before_sample=before)
    core=c.road.core
    run=core.run
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    refresh=None
    class Tap:
        def __getattr__(self,name):
            return getattr(lib,name)
        def retro_set_video_refresh(self,callback):
            nonlocal refresh
            @type(callback)
            def listen(ptr,width,height,pitch):
                callback(ptr,width,height,pitch)
                if 30883<=now<=33990:
                    raw=ctypes.string_at(ptr,pitch*height)
                    screen=b''.join(raw[y*pitch:y*pitch+2*width]for y in range(height))
                    high=ctypes.string_at(lib.retro_get_memory_data(2)+65536,65536)
                    print(now,width,height,r.sha(screen),r.sha(high),file=out)
            refresh=listen
            lib.retro_set_video_refresh(refresh)
    def inspect(*args,**kwargs):
        with patch.object(ctypes,'CDLL',return_value=Tap()):
            run(*args,**kwargs)
    with open('war.tsv','w')as out,patch.object(core,'run',inspect):
        c.worker(digest,path,settings,before_sample=before)


if __name__=='__main__':
    worker(*sys.argv[1:])
