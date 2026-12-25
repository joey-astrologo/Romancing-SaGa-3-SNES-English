"""40D storage transfer on the controller route and with protected equipment."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from . import marjoram_intrusion as m, extended_check
from .remaster import check

ROOT=m.ROOT/'gear'
MODES=('original','english','protected-original','protected-english')


def worker(sha,mode):
    cart=Path.cwd()/'test.sfc'
    image=cart.read_bytes()
    check(mode in MODES and m.r.sha(image)==sha,'Wrong seizure cartridge')
    english=mode.endswith('english')
    at=0x53c9a4 if english else 0x4271a5
    check(image[at:at+2]==b'\x4f\x26','Expected seizure command')
    route=m.route
    key,_=m.plan('normal' if english else 'control')
    tape=route.tape('katarina',11000,key)
    lib=route.storm.s.t.k.road.a.library()
    def press(frame,_):
        t=frame-1
        if t in (10736,10738):
            ram=lib.retro_get_memory_data(2)
            def read(p,n):
                return ctypes.string_at(ram+p,n)
            check(int.from_bytes(read(0x78,3),'little')==at+t-10736 and read(0xd51b,2)==b'\x0d\x04',
                  'Wrong confiscation tick')
            if t==10736 and mode.startswith('protected'):
                for p,b in ((0xf047,b'\x70'),(0xf04d,b'\x71\x14'),(0xf32a,b'\x70\x03\x14\x02'),(0xf37e,b'\x62')):
                    ctypes.memmove(ram+p,b,len(b))
            data=read(0xf319,1)+read(0xf047,8)+read(0xf32a,64)+read(0xf36a,256)
            Path(f't{t}.bin').write_bytes(data)
        return None if tape[t]==255 else tape[t]
    core=route.core
    with patch.object(core,'button',press),patch.dict(core.NATURAL,{'field-katarina':{11000:'cell'}}):
        core.run(m.r.CORES/'snes9x_libretro.dylib',cart,m.r.fills()['FF'],'field-katarina')


def record(folder,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    def capture(mode):
        image=trial if mode.endswith('english')else base
        m.route.throne_hair._capture(folder/mode,image,m.r.sha(image),mode,module='tools.marjoram_intrusion_gear')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,MODES))


def verify(folder=ROOT,*,parent=m.PARENT,candidate=m.SHA):
    for mode in MODES:
        path=folder/mode
        check((path/'sha256.txt').read_text().strip()==(candidate if mode.endswith('english')else parent),
              'Wrong confiscation image')
        before,after=[(path/f't{t}.bin').read_bytes()for t in(10736,10738)]
        extended_check.check_storage(before,after,mode.startswith('protected'))
    for prefix in ('','protected-'):
        for name in ('t10736.bin','t10738.bin','cell.png'):
            check((folder/(prefix+'original')/name).read_bytes()==(folder/(prefix+'english')/name).read_bytes(),
                  'Different storage or cell')
    return len(MODES)


if __name__=='__main__':
    worker(*sys.argv[1:])
