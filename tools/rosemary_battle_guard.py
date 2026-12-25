"""Additional Cudgel condition for the received versus destroyed item notice."""
from . import rosemary_battle as b
from .remaster import check

h,q,r=b.h,b.q,b.r
ROOT=b.ROOT/'guard'
SHA='830a3da11ccbab1613e7c7dfeb511d3a0ee965e21019271649b9bfb807768d9b'
START=0x61d830


def sources(image):
    base=b.parent.read()
    for start,end in ((0x3ee415,0x3ee47a),(0x26625,0x26652),(0x2e09c,0x2e0ce),(0x2ce72,0x2cee6),
                      (0x3e0000,0x3e0140),(0x3e0f00,0x3e1d00)):
        check(image[start:end]==base[start:end], 'Changed item or skill dispatch at '+hex(start))
    marked=[i for i in range(256) if image[0x3e0f0d+14*i]&128]
    weapons={i:tuple(k for k in image[0x3e0002+i*4:0x3e0004+i*4] if k in marked)
             for i in range(8,80)}
    shatter={i:v for i,v in weapons.items() if v}
    check(marked==[8,10,11,12,13,14,92]and image[0x3e00a4:0x3e00a8]==h('2c0fffff')
          and shatter=={13:(14,),15:(14,),18:(14,),36:(13,),37:(13,),45:(92,),46:(92,)},
          'Unexpected item destruction flag')
    return shatter


def guarded(image):
    """Apply to an image with rosemary_battle already installed."""
    ref=b.parent.read()
    original=dict(b.recipe(ref))
    for addr,data in original.items():
        check(image[addr:addr+len(data)]==data,'Missing earlier notice patch at '+hex(addr))
    sources(image)
    # Query the system code after the item check. Branch back to the shared
    # original-item path unless this is exactly the "received" code.
    code=h('0848a546c929f00668285c70ded8a565c913d0f46828')+b._notice(5)
    for j in range(4):
        code+=q.transfer(0xde40+j*176,0x8a30+j*512,176,0x61)
    code+=q.s.c.q.wait(41560)+h('cad0fdab7afa68a6aa286b')
    lo,hi=START+len(original[START]),START+len(code)
    check((lo,hi)==(0x61d8af,0x61d8bd),'Changed item reader footprint')
    a,z=lo-0x400000,hi-0x400000
    check(image[lo:hi]==image[a:z]==r.rom_bytes()[a:z] and
          all(i.to_bytes(3,'little')not in image for i in range(lo,hi)),'Occupied guard extension')
    return q.s.anise.join(image,image,[(START,code)])


def assisted(root=ROOT/'forced'):
    """Probe an impossible item combination by forcing a destruction flag."""
    import ctypes
    import os
    from pathlib import Path
    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    core=q.n.th.core
    lib=q.n.th.loanne_gate.a.library()
    base=b.parent.read()
    trial=b.apply(base)
    guarded_image=guarded(trial)
    keys=q.tape(base)
    state=(b.PROOF/'control'/'cpu61131.bin').read_bytes()
    check(r.sha(guarded_image)==SHA and state==(b.PROOF/'trial'/'cpu61131.bin').read_bytes(),
          'Changed pre-award checkpoint')
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    previous=Path.cwd()
    shots={}
    def press(t,hero):
        if t==1:
            check(lib.retro_unserialize(state,len(state)),'Checkpoint failed')
        mem=lib.retro_get_memory_data(2)
        if t==5:
            flag=ctypes.c_uint8.from_address(mem+0x91c)
            check(flag.value==0,'Unexpected preexisting notice')
            flag.value|=2
        if t in (13,16):
            raw=ctypes.string_at(mem,131072)
            check(raw[0x91c]==2 and raw[0x946]==41 and raw[0x965]==20 and
                  raw[0x9aa:0x9ad]==h('799afd'),'Unexpected destruction source')
        value=keys[61131+t-1]
        return None if value==255 else value
    for name,img in zip(('control','trial','guard'),(base,trial,guarded_image)):
        with TemporaryDirectory()as folder,patch.dict(core.NATURAL,{'names':{}}),\
                patch.object(core,'button',press),patch.object(core,'natural_shots',return_value={20:name}):
            path=Path(folder)
            (path/'test.sfc').write_bytes(img)
            try:
                os.chdir(path)
                core.run(r.CORES/'snes9x_libretro.dylib',path/'test.sfc',r.fills()['FF'],'names')
            finally:
                os.chdir(previous)
            png=(path/(name+'.png')).read_bytes()
            (root/(name+'.png')).write_bytes(png)
            shots[name]=r.sha(png)
    check(shots['control']==shots['guard']=='6e80181059ae8c46ce3da089d86522a9887726c7e8d6a6223c24de62b43bb2a4'
          and shots['trial']=='76902ea789badd0020ee75a5b695037da0376591c562cbd024b988bf4d351ff8',
          'Unexpected shatter screen')
    return shots


FIELD=(b.FIELD[0],'6b2c31f4fce4412a3c4cc0cda6b00bd02ae68b4b634157bf84551c37446ba100')
DELTA='c918d45656da075a2edcbf7b56a4f9ffd93bf5c0d6d069641ba1a2c26e4747bb'
TRACE='3ab7e9f6fca967668198db60afea0e04237fc467b0678861ce2801384fef76df'


def apply(image):
    return guarded(b.apply(image))


def replay(root,control,trial,*,workers=2):
    return b._replay(root,control,trial,apply,workers)


def verify(root,control,trial,*,write=False):
    return b._verify(root,control,trial,write,apply,FIELD,DELTA)


def route(root,session,digest):
    return b._route(root,session,digest,FIELD,TRACE)


def standalone(*,write=False):
    """Reuse the original cold control and recheck the new cold trial."""
    from . import oregano_battle as o
    base=b.parent.read()
    trial=apply(base)
    check(r.sha(trial)==SHA,'Unexpected guarded digest')
    pair=(b.PROOF/'trial',ROOT/'trial')
    for name in ('screens.z','turns.tsv',*(f'cpu{t}.bin'for t in b.frames.SNAPS)):
        check((pair[0]/name).read_bytes()==(pair[1]/name).read_bytes(),'Changed guard timing '+name)
    z=o.m.q.n.z
    streams=[z.stream(d/'memory.z',131072,b.frames.STEPS)for d in pair]
    diff={t:z.changes(x,y) for (t,x),(_,y) in zip(*streams) if x!=y}
    check(diff=={61138:{0x1f54:(184,164),0x1f55:(254,224),0x1f56:(126,179),0x1f57:(64,254),0x1f6a:(86,92)},
                 61139:{0x9fa:(229,224),0x1f55:(0,170)}},'Changed shatter-guard footprint')
    return verify(ROOT,base,trial,write=write)
