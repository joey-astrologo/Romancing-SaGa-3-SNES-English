"""Controller tapes from the three protagonists' openings to Loanne."""
import ctypes
import json
from pathlib import Path
import sys
import zlib
from unittest.mock import patch
from . import cumin_travel_run as travel, thyme_kitchen as kitchen, juniper_names
from .remaster import check

r=travel.t.r
road=kitchen.road
ROOT=r.WORK/'cumin-walk'
TOWN=114800
THOMAS='1dbfe6c364aa052d2d1a7269eb259300c202a3e9b86deda122ed310c16ef7211'


def image():
    cart=(travel.ROOT/'voices/test.sfc').read_bytes()
    check(r.sha(cart)==travel.SHA,'Wrong experimental image')
    return cart


def thomas():
    tape=kitchen.tape()
    check(r.sha(tape)==THOMAS,'Different Thomas opening')
    return tape


SEEDS={'sarah':'aa7206661c9130ed6d9aa977e6de3368652410e114d35ede90b1405f25fc4564',
       'ellen':'3f01bd4609cdae1cb6e06e3bef17008442dd045b62269bf67dace7987233f5fb'}


def sister(hero):
    source=travel.t.c.FINAL/'routes'/hero
    states=zlib.decompress((source/'states.z').read_bytes())
    schedule,at=juniper_names.keys(hero,'Luna',creation_delete=True)
    check(r.sha(states)==SEEDS[hero]and len(states)==1283*(37000-at+10),'Changed camp tape')
    def button(n):
        if n<300:
            return 3 if n>=120 and n%30<4 else 255
        return next((key for tick,key in schedule.items()if tick<=n<tick+4),255)
    data=bytearray(bytes(button(i)for i in range(1,at-9))+states[1282::1283])
    # The four Yew rumor releases occur after the inner logger saves states.z.
    shots=json.loads((source/'core.json').read_text())['captures']
    waits=[int(n)-12 for n,key in shots.items()if key.startswith('page')]
    check(len(waits)==4 and len(data)==37000,'Missing rumor waits')
    for tick in waits:
        data[tick:tick+15]=bytes([255])*15
    return bytes(data)


def worker(digest,path,settings,*,before_sample=None,decode=None):
    settings=json.loads(settings)
    tape=Path(path).read_bytes()
    lo,hi=settings['lo'],len(tape)
    shots={i-lo:f't{i}'for i in settings['shots']}
    checkpoints=set(settings['checkpoints'])
    check(r.sha(tape)==settings['sha']and max(shots)==hi-lo and min(shots)>0,'Wrong input')
    lib=road.a.library()
    cart=Path.cwd()/'test.sfc'
    check(r.sha(cart.read_bytes())==digest,'Wrong image')
    def press(frame,hero):
        tick=lo+frame-1
        if lo and frame==1:
            raw=Path(settings['state']).read_bytes()
            check(lib.retro_unserialize(raw,len(raw)),'Wrong state')
        if tick in checkpoints:
            state=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(state,len(state)),'Cannot save')
            Path(f's{tick}.bin').write_bytes(state.raw)
        ptr=lib.retro_get_memory_data(2)
        if before_sample is not None:
            before_sample(tick,ptr)
        ram=ctypes.string_at(ptr,0x20000)
        if tick in checkpoints or tick in settings['ram']or tick==hi-1:
            Path(f'w{tick}.bin').write_bytes(ram)
        def val(addr,n=2):
            return int.from_bytes(ram[addr:addr+n],'little')
        print(tick,f'{val(0xd51b):03X}',f'{val(0xd0a7):03X}',val(0xd9aa),val(0xd9ac),
              f'{val(0x78,3):06X}',f'{val(0x7b):04X}',val(0x76,1),val(0x77,1),
              val(0x914),val(0xf30a,4),val(0xf31a),r.sha(ram[0xf000:0xf500]),r.sha(ram),tape[tick],file=log)
        if decode is not None:
            return decode(tape[tick])
        return None if tape[tick]==255 else tape[tick]
    with open('field.tsv','w')as log,patch.object(road.core,'button',press),patch.dict(road.core.NATURAL,{'field-thomas':shots}):
        road.core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-thomas')


def capture(folder,cart,tape,shots=(),*,state=None,checkpoints=(),ram=()):
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=int(state.stem[1:])if state else 0,state=str(state.resolve())if state else '',
              shots=sorted(set([*shots,len(tape)])),checkpoints=checkpoints,ram=ram,sha=r.sha(tape))
    road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.cumin_walk')


if __name__=='__main__':
    worker(*sys.argv[1:])
