"""Read-only timing and video measurements on the companion openings."""
import ctypes
from pathlib import Path
from unittest.mock import patch
import zlib
from . import oregano_battle_probe as p
from .remaster import check

r=p.r
START={'ellen':(19631,), 'sarah':(15258,24887), 'monika':(19861,)}


def ranges(hero):
    return tuple(t for start in START[hero]for t in range(start-10,start+100))


def retained(hero,tick):
    if hero=='sarah' and tick>=24887:
        return ((0x1f42,1),*((0x8a30+j*512,208 if j<2 else 224) for j in range(4)))
    return ((0x1f2f,18),(0x8430,176),(0x8630,176))


def worker(digest,hero):
    check(r.sha(Path('test.sfc').read_bytes())==digest,'Wrong battle image')
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    original=p.route.yew.ash.camp_spaces.camp.names.core.run
    core=p.route.yew.ash.camp_spaces.camp.names.core
    frames=set(ranges(hero))
    saved={s+j for s in START[hero]for j in (-7,16,28)}
    video=zlib.compressobj(1)
    memory=zlib.compressobj(1)
    buttons=bytearray()
    def observe(*args,**kwargs):
        press=core.button
        def drive(frame,hero):
            key=press(frame,hero)
            buttons.append(key if key is not None else 255)
            return key
        with patch.object(core,'button',drive):
            original(*args,**kwargs)
    class Monitor:
        tick=0
        def __getattr__(self,key):
            return getattr(lib,key)
        def retro_set_video_refresh(self,source):
            @type(source)
            def record(ptr,w,h,pitch):
                source(ptr,w,h,pitch)
                if ptr and self.tick>=8700:
                    raw=ctypes.string_at(ptr,pitch*h)
                    pixels=raw if pitch==2*w else b''.join(raw[j*pitch:j*pitch+2*w]for j in range(h))
                    print(self.tick,w,h,r.sha(pixels),file=log)
                    if self.tick in frames:
                        out.write(video.compress(pixels))
            self.record=record
            lib.retro_set_video_refresh(record)
        def retro_run(self):
            self.tick+=1
            lib.retro_run()
            if self.tick>=8700:
                raw=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                print(self.tick,raw[0x9aa:0x9ad][::-1].hex(),raw[0x99e:0x9a0][::-1].hex(),
                      raw[0x97e:0x982].hex(),raw[0x914:0x916].hex(),r.sha(raw),file=ram)
                if self.tick in frames:
                    packets.write(memory.compress(raw))
                elif self.tick>START[hero][0]:
                    clean=bytearray(raw)
                    for pos,n in retained(hero,self.tick):
                        remains.write(raw[pos:pos+n])
                        clean[pos:pos+n]=bytes(n)
                    remains.write(bytes.fromhex(r.sha(clean)))
                if self.tick in saved:
                    buf=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(buf,len(buf)),'Missing battle snapshot')
                    Path(f'cpu{self.tick}.bin').write_bytes(buf.raw)
    with open('remains.bin','wb')as remains,open('video.tsv','w')as log,open('state.tsv','w')as ram,open('screens.z','wb')as out, \
         open('memory.z','wb')as packets,patch.object(ctypes,'CDLL',return_value=Monitor()),patch.object(core,'run',observe):
        p.route.worker(hero,'Luna',digest)
        out.write(video.flush())
        packets.write(memory.flush())
        Path('keys.bin').write_bytes(buttons)


def capture(root,image,hero):
    p.j.f.mastery.q.n.th.loanne_gate.h._capture(root/hero,image,r.sha(image),hero,module='tools.oregano_battle_frames')


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
