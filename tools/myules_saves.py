"""Private battery saves from the natural Tatyana recruitment and forced alias rolls."""
import ctypes
from pathlib import Path
import json
import sys
from unittest.mock import patch
from . import hemlock_third as cart, core_boot as core, savegame
from .remaster import check

t,r=cart.third,cart.r
ROOT=r.WORK/'myules-saves'
CART=cart.ROOT/'test.sfc'
SAVE={21950:'street',22150:'party',22272:'slots',22400:'saved'}
SAVE_KEYS={22000:core.SELECT,22170:core.UP,22220:core.A,22340:core.A}
LOAD={295:'load',680:'restored',940:'party',1130:'status'}  # Active Equipment panel
LOAD_KEYS={780:core.SELECT,990:core.A,1040:core.DOWN,1080:core.A}


def worker(digest,libname,seed,roll):
    from . import dill_storm
    load=seed!='new'
    from . import fennel_input
    storm=not load and dill_storm.inserted(Path('test.sfc').read_bytes())
    bedroom={} if load else fennel_input.town(Path('test.sfc').read_bytes())
    data=Path(seed).read_bytes()if load else savegame.BLANK
    check(len(data)==8192 and r.sha(Path('test.sfc').read_bytes())==digest,'Wrong inputs')
    path=r.CORES/(libname+'_libretro.dylib')
    lib=ctypes.CDLL(str(path))
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    standard=core.button
    # The roaming girl reaches these steps later on the two bsnes cores.
    # Continue answering on the same cadence until the street is clear.
    shift=0 if load or libname=='snes9x' else 1500
    check(roll=='cold' or load or (not shift and roll in '01234567' and len(roll)==1),'Invalid roll')
    def key(frame,route):
        if storm and 2610<=frame<=2673:
            return dill_storm.button(frame-1)
        if frame-1 in bedroom:
            return bedroom[frame-1]
        if shift and 21900<=frame<21900+shift:
            return core.A if frame%150<3 else None
        tick=frame-shift if frame>=21900 else frame
        if tick in ((681,941,1130) if load else (21950,22151,22273,22400)):
            ram=lib.retro_get_memory_data(2)
            if ram:
                Path(f'w{tick}.bin').write_bytes(ctypes.string_at(ram,0x20000))
        if load and tick<=680:
            return (core.START if 120<=tick<300 and tick%30<4 else core.A if 330<=tick<334 else None)
        if not load and tick<=21950:
            if roll!='cold' and tick==21457:
                ram=lib.retro_get_memory_data(2)
                check(ctypes.string_at(ram+0xef10,2)==b'\x9c\x08','Wrong native roll')
                ctypes.memmove(ram+0xef10,bytes([0x1c+32*int(roll)]),1)
            return t.keys(tick,standard)
        keys=LOAD_KEYS if load else SAVE_KEYS
        return next((v for at,v in keys.items() if at<=tick<at+4),None)
    route='load'if load else 'save'
    shots=LOAD if load else {k+shift:v for k,v in SAVE.items()}
    if shift:
        shots.update({19776:'approach',19997:'catch',21890:'alias'})
    with patch.dict(core.NATURAL,{route:shots}),patch.object(core,'button',key):
        core.run(path,Path.cwd()/'test.sfc',data,route)
    final=Path('final.srm').read_bytes()
    check(len(final)==8192 and (final==data)==load,'Unexpected save behavior')
    Path('battery.bin').write_bytes(final)
    Path('run.json').write_text(json.dumps(dict(roll=roll,seed=r.sha(data),sram=r.sha(final),core=libname)))


def capture(folder,image,libname='snes9x',seed=None,roll='cold'):
    t.g.h._capture(folder,image,r.sha(image),libname,'new' if seed is None else str(seed.resolve()),str(roll),
                   module='tools.myules_saves')


def versions():
    from . import juniper_journal as j
    table={'native':r.rom_bytes(),'juniper':(j.latest.DEST/j.ROM).read_bytes(),
           'hemlock':(cart.h.FINAL/'test.sfc').read_bytes(),'third':CART.read_bytes()}
    check([r.sha(x)for x in table.values()]==[r.HASHES['japanese'],j.SHA,cart.h.BALANCED,cart.SHA],
          'Unexpected Myules save versions')
    return table


def compatibility(root):
    """Load each alias through previous cartridges with the same Snes9x controls."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/'previous'/name/str(i),image,
                          'snes9x',root/f'roll{i}/battery.bin',i)
              for i in range(8) for name,image in versions().items() if name!='third']
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
