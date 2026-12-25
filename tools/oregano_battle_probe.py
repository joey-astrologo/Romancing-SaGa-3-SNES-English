"""Low-frequency snapshot of battle windows in the three companion openings."""
from pathlib import Path
from unittest.mock import patch
import ctypes
import zlib
from . import marjoram as j, yew_rumors as route
from .remaster import check

r=j.r
ROOT=r.WORK/'oregano-battle'


def worker(digest,hero):
    check(r.sha(Path('test.sfc').read_bytes())==digest,'Changed battle image')
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    video=zlib.compressobj(1)
    class Monitor:
        tick=0
        def __getattr__(self,key):
            return getattr(lib,key)
        def retro_set_video_refresh(self,source):
            @type(source)
            def observe(ptr,w,h,pitch):
                source(ptr,w,h,pitch)
                if ptr and self.tick>=8700 and self.tick%20==0:
                    raw=ctypes.string_at(ptr,pitch*h)
                    active=raw if pitch==2*w else b''.join(raw[k*pitch:k*pitch+2*w]for k in range(h))
                    out.write(video.compress(active))
            self.observe=observe
            lib.retro_set_video_refresh(observe)
        def retro_run(self):
            self.tick+=1
            lib.retro_run()
            if self.tick>=8700:
                raw=ctypes.string_at(lib.retro_get_memory_data(2)+0x900,256)
                def get(i,n=2):
                    return raw[i:i+n][::-1].hex()
                print(self.tick,get(0xaa,3),get(0x9e),get(0x7e),get(0x80),get(0x42,1),get(0x65,1),file=log)
    with patch.object(ctypes,'CDLL',return_value=Monitor()),open('status.tsv','w')as log,open('every.z','wb')as out:
        route.worker(hero,'Luna',digest)
        out.write(video.flush())


def capture(hero):
    j.f.mastery.q.n.th.loanne_gate.h._capture(ROOT/'survey'/hero,j.read(),j.SHA,hero,module='tools.oregano_battle_probe')


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
