"""Identify the precise torch animation after Continue, independently in each core."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import marjoram as m, core_boot as core, throne_hair
from .remaster import check

r=m.r
ROOT=m.ROOT/'hall'
FRAMES=range(1350,1561)


def source(build,lib):
    return build.FINAL/'safety/saves'/f'{lib}-load-{lib}-elm-elm'


def worker(digest,lib,tick='1450'):
    path=r.CORES/(lib+'_libretro.dylib')
    actual=ctypes.CDLL(str(path))
    seed=(source(m.f,lib)/'initial.srm').read_bytes()
    image=Path('test.sfc').resolve()
    check(r.sha(image.read_bytes())==digest,'Wrong torch trial')
    class Monitor:
        frame=0
        def __getattr__(self,k):
            return getattr(actual,k)
        def retro_set_video_refresh(self,source):
            @type(source)
            def collect(ptr,w,h,pitch):
                source(ptr,w,h,pitch)
                if ptr and self.frame in FRAMES:
                    data=ctypes.string_at(ptr,pitch*h)
                    line=w*2
                    raw=b''.join(data[i*pitch:i*pitch+line]for i in range(h))
                    print(self.frame,w,h,pitch,r.sha(raw),file=log)
            self.callback=collect
            actual.retro_set_video_refresh(collect)
        def retro_run(self):
            self.frame+=1
            actual.retro_run()
    shots=dict(core.LOAD_SHOTS)
    shots[int(tick)]=shots.pop(1450)
    with open('motion.tsv','w')as log,patch.object(ctypes,'CDLL',return_value=Monitor()),patch.object(core,'LOAD_SHOTS',shots):
        core.run(path,image,seed,'load')
    check(Path('final.srm').read_bytes()==seed,'Load changed SRAM')


def record(sides=(('old',m.f),('new',m),('phase',m.f))):
    def capture(job):
        lib,side,build=job
        throne_hair._capture(ROOT/lib/side,build.read(),build.SHA,lib,'1449' if side=='phase' else '1450',module='tools.marjoram_hall')
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(capture,[(lib,side,build)for lib in r.LIBRETRO for side,build in sides]))


if __name__=='__main__':
    worker(*sys.argv[1:])


def torches(old,new,phase):
    from PIL import Image,ImageChops
    def load(path):
        with Image.open(path) as image:
            return image.convert('RGB')
    before,after,earlier=map(load,(old,new,phase))
    scale=before.width//256
    check(scale in (1,2) and before.size==after.size==earlier.size==(scale*256,224)
          and after.tobytes()==earlier.tobytes(),'Incorrect hallway phase')
    delta=ImageChops.difference(before,after)
    for x,y in [(56,68),(152,84),(192,84),(8,204)]:
        box=(x*scale,y,(x+9)*scale,y+11)
        check(sum(p!=(0,0,0)for p in delta.crop(box).getdata())==47*scale,'Changed flame footprint')
        delta.paste((0,0,0),box)
    check(delta.getbbox() is None,'Non-torch hall difference')
    return 188*scale


def verify():
    results={}
    for lib in r.LIBRETRO:
        folder=ROOT/lib
        base=source(m.f,lib)
        seed=(base/'initial.srm').read_bytes()
        for side,build in [('old',m.f),('new',m),('phase',m.f)]:
            here,ref=folder/side,source(build,lib)
            check((here/'sha256.txt').read_text().strip()==(ref/'image.sha256').read_text().strip()==build.SHA
                  and (ref/'initial.srm').read_bytes()==(ref/'final.srm').read_bytes()==seed,'Wrong Continue source')
            game=json.loads((here/'core.json').read_text())
            if side=='phase':
                game['captures']['1450']=game['captures'].pop('1449')
            check(game==json.loads((ref/'core.json').read_text()),'Wrong Continue state')
            for name in game['captures'].values():
                if name!='hall' or side!='phase':
                    check((here/(name+'.png')).read_bytes()==(ref/(name+'.png')).read_bytes(),'Different Continue frame')
            rows=(here/'motion.tsv').read_text().splitlines()
            check([int(row.split()[0]) for row in rows]==list(FRAMES),'Missing motion samples')
        check((folder/'old/motion.tsv').read_bytes()==(folder/'phase/motion.tsv').read_bytes(),'Unstable replay')
        results[lib]=torches(*(folder/side/'hall.png'for side in ('old','new','phase')))
    return results
