"""Read-only Snes9x video observations during Ellen's mastery and later exits."""
import ctypes
from pathlib import Path
from unittest.mock import patch
import zlib

from . import fennel_knee as k
from .remaster import check

r=k.r
FILES={'phase.tsv','motion.z'}
WATCH=(25000,37000)


def window(name):
    t=k.START[k.NAMES.index(name)]
    return range(t-10,t+110)


def worker(digest,name):
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    motion=zlib.compressobj(1)
    observed=window(name)
    check(r.sha(Path('test.sfc').read_bytes())==digest,'Changed Ellen image')

    class Observer:
        frame=0

        def __getattr__(self,key):
            return getattr(lib,key)

        def retro_set_video_refresh(self,source):
            @type(source)
            def collect(ptr,w,h,pitch):
                source(ptr,w,h,pitch)
                if ptr and WATCH[0]<=self.frame<=WATCH[1]:
                    data=ctypes.string_at(ptr,pitch*h)
                    raw=data if pitch==2*w else b''.join(data[j*pitch:j*pitch+2*w]for j in range(h))
                    print(self.frame,w,h,r.sha(raw),file=log)
                    if self.frame in observed:
                        out.write(motion.compress(raw))
            self.callback=collect
            lib.retro_set_video_refresh(collect)

        def retro_run(self):
            self.frame+=1
            lib.retro_run()

    with open('phase.tsv','w')as log,open('motion.z','wb')as out,patch.object(ctypes,'CDLL',return_value=Observer()):
        k.worker(digest,name)
        out.write(motion.flush())


def capture(root,image,name):
    k.m.q.n.th.loanne_gate.h._capture(root,image,r.sha(image),name,module='tools.marjoram_knee_frames')


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


# Frame hashes cover every refresh from the late forest battle to the end of
# the walking route. The anchor predates the Fennel mastery hook.
PHASE={
    'Luna':('4c7b69c99cbbf8e118b30167c81dc8a0aa3ec10881ea55e2b0f72302df6b7198',
            '8bc7d79755ee1db72d04942d783034e71dcaf43440db2eea736a9cf97b0eef6f',
            '99a7bef648f5bb82599756cf010d67e8ad60648114ca9a52903ba5cb87a6218b'),
    'WWWWWWWW':('d61de277f63cdc4b2cbcc6c793b0601afa74bd39d9533ce3ae15cbac9a95ece2',
                'd61de277f63cdc4b2cbcc6c793b0601afa74bd39d9533ce3ae15cbac9a95ece2',
                'fd34a508a37c1581c55dfe0a840978258bd09b019a1f85c6178cd383fe7f0ad8')}


def _ledger(folder,digest):
    raw=(folder/'phase.tsv').read_bytes()
    check(r.sha(raw)==digest,'Different Ellen video trace at '+str(folder))
    values={}
    for t,row in enumerate(raw.decode().splitlines(),WATCH[0]):
        frame,w,h,stamp=row.split()
        check((int(frame),int(w),int(h))==(t,256,224),'Missing Ellen video frame')
        values[t]=stamp
    check(t==WATCH[1],'Incomplete Ellen video')
    return values


def _ink(raw,source,end):
    # Use the Japanese letter and outline at 32,35 and 32,34 to follow the fade.
    shades=[source[y*512+64:y*512+66]for y in (35,34)]
    for text,top in (('You acquire',31),('Knee Split!',47)):
        ink,_=k.m.rewards.latin.compose(text,k.m.rewards.batch.FONT)
        outline={(x+dx,y+dy)for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        for expected,mask in zip(shades,(ink,outline)):
            check(all(raw[(top+y)*512+64+2*x:(top+y)*512+66+2*x]==expected
                      for x,y in mask if top+y<end),'Wrong title ink, outline or fade')


def verify(anchor,control,trial,name):
    from itertools import zip_longest
    from tempfile import TemporaryDirectory
    folders=anchor,control,trial
    logs=[_ledger(p,d) for p,d in zip(folders,PHASE[name])]
    first=k.START[k.NAMES.index(name)]+2
    active=range(first,first+44)
    changed=[t for t,stamp in logs[0].items()if logs[2][t]!=stamp]
    check(changed==list(active),'Video outside title changed')
    restored=[t for t,stamp in logs[0].items()if logs[1][t]!=stamp]
    check((name=='Luna' and len(restored)==452 and min(restored)==29444)or
          (name=='WWWWWWWW' and not restored),'Unexpected former timing difference')
    observed=window(name)
    frames=[k.m.q.n.z.stream(folder/'motion.z',114688,observed) for folder in folders]
    for tick,*packets in zip_longest(observed,*frames):
        check(all(p is not None and p[0]==tick and r.sha(p[1])==log[tick]
                  for p,log in zip(packets,logs)),'Mismatched Ellen screenshot')
        before,original,after=[p[1] for p in packets]
        check(before==original,'Changed Japanese panel')
        if tick not in active:
            check(after==before,'Panel motion differs outside notice')
            continue
        end=55 if tick==first else 63
        masked=bytearray(after)
        for y in range(31,end):
            i=y*512+60
            masked[i:i+194]=before[i:i+194]
        check(masked==before,'Changed pixels beyond Knee Split')
        _ink(after,before,end)
        if tick==first+25:
            with TemporaryDirectory()as tmp:
                path=Path(tmp)/'example.png'
                for folder,(_,raw)in zip(folders,packets):
                    k.m.q.n.z.gate.a.CORE.png(path,raw,256,224,512,2)
                    check(path.read_bytes()==(folder/'mastery.png').read_bytes(),'Detached motion thumbnail')
    return dict(start=first,end=active[-1],visible=len(active),raw=len(observed),
                frames=len(logs[0]),restored=len(restored))
