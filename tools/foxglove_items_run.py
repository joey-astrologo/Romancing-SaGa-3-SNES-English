"""Catch all eight item combinations and two presentation speeds."""
import json
from . import foxglove_items as t,foxglove_muse_run as m,pidona_watch_run as w
from .remaster import check

r,c,ROOT=t.r,m.c,t.ROOT/'checked'
HASH={32:'502b8c95e6a353af27d523970cdcb5e06d9dfc653683f6c8625e631b6d1815cb',
      80:'5739c4b3cbebe781c7c9758bd9537b3b16ef304a22a6886c99227eccda9a87db'}
START=m.START
CHECKPOINT=147912
INSERT=148270
ALL=(7,0,1,2,3,4,5,6)
MOVIE=range(148300,149101)
SIDES={0:'base',32:'fast',80:'slow'}


def bag(mask):
    return bytes(v for i,n in enumerate(t.IDS)if mask&(1<<i)for v in(n,1))


def inputs(mask,hold):
    check(mask in ALL and hold in SIDES,'Unknown items case')
    lo,tape,_=w.inputs('items',True)
    if mask!=7:
        lo=CHECKPOINT
    shift=96 if hold==80 else 0
    frames=[148390]
    if mask&1:
        frames.append(148530+shift)
    if mask&2:
        frames.append(148640+shift)
    if mask&4:
        frames.extend([148799+shift,148996])
    return lo,tape,frames


def record(root,cart,hold,mask):
    side=SIDES[hold]
    lo,tape,shots=inputs(mask,hold)
    path=root/str(mask)/side
    file=path.with_suffix('.keys')
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('xb')as out:
        out.write(tape)
    source=m.SEED if mask==7 else root/'7'/side
    ram=[*shots,lo,144853,CHECKPOINT,INSERT,148390,148530,148640,148799,148910,149010,149020,149060]
    opts=dict(lo=lo,state=str(source/f's{lo}.bin'),shots=shots+[len(tape)],
              checkpoints=[CHECKPOINT]if mask==7 else[],ram=ram,sha=r.sha(tape),mask=mask)
    c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),module='tools.foxglove_items_run')


def paired(root,control,trial,hold=80,*,baseline=True):
    from concurrent.futures import ThreadPoolExecutor
    def capture(speed):
        for mask in ALL:
            record(root,trial if speed else control,speed,mask)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,(0,hold)if baseline else(hold,)))


if __name__=='__main__':
    import ctypes,sys
    mask=json.loads(sys.argv[3])['mask']
    def before(tick,ptr):
        def swap(addr,old,new):
            check(ctypes.string_at(ptr+addr,len(old))==old and len(old)==len(new),'Wrong item fixture')
            ctypes.memmove(ptr+addr,new,len(new))
        if tick==START:
            for a,(old,new)in w.s.flags('remain').items():
                swap(a,bytes([old]),bytes([new]))
        if tick==144853:
            swap(0x78,t.h('8f664d9466'),t.h('ab7ffbb27f'))
            swap(0xd51b,t.h('6005'),t.h('6a05'))
        if tick==INSERT:
            items=bag(mask)
            if items:
                swap(0xf33a,t.h('ff00')*(len(items)//2),items)
    if mask!=7:
        c.worker(*sys.argv[1:],before_sample=before)
        sys.exit()
    from pathlib import Path
    from unittest.mock import patch
    core=c.road.core
    lib=c.road.a.library()
    original=core.run
    frames=[]
    seen={}
    def movie(*args,**kwargs):
        button=core.button
        now=0
        def press(frame,hero):
            nonlocal now
            now=START+frame
            return button(frame,hero)
        class Tap:
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                @type(callback)
                def collect(ptr,width,height,pitch):
                    callback(ptr,width,height,pitch)
                    if ptr and now in MOVIE:
                        raw=ctypes.string_at(ptr,pitch*height)
                        data=b''.join(raw[i*pitch:i*pitch+2*width]for i in range(height))
                        key=r.sha(data)
                        if key not in seen:
                            seen[key]=len(seen)
                            core.png(Path(f'frame{seen[key]}.png'),data,width,height,2*width,2)
                        frames.append((now,seen[key]))
                self.refresh=collect
                lib.retro_set_video_refresh(self.refresh)
        with patch.object(core,'button',press),patch.object(ctypes,'CDLL',return_value=Tap()):
            original(*args,**kwargs)
    with patch.object(core,'run',movie):
        c.worker(*sys.argv[1:],before_sample=before)
    check([i for i,k in frames]==list(MOVIE),'Lost inventory frames')
    Path('movie.json').write_text(json.dumps([k for i,k in frames]))
