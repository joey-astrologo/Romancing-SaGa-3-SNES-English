"""Recover the original item renderer's return stack and timing on non-Cudgel rewards."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from . import coriander as parent, item_forest as forest, rosemary_battle_guard as guard
from .remaster import check

r,b,h=guard.r,guard.b,guard.h
ROOT=r.WORK/'coriander-battle'
START=0x61e230


def edits(image):
    prior=parent.read()
    for low,high in ((0x2ce72,0x2cefc),(0x3ea414,0x3ea457),(0x20707,0x20727),(0x3d9826,0x3d982a),
                     (0x3eaada,0x3eab45),(0x18de70,0x18def0),(guard.START,guard.START+141)):
        check(image[low:high]==prior[low:high],'Changed victory source at '+hex(low))
    # C2:CE72 fixes the popup's origin at (04,04). The last line always
    # starts at (04,06). Replace two direct-page INCs and the tiny JSR by
    # the same coordinate pair and first part of the existing C2:0707 lookup.
    # The JSL still pushes C2:CEE9. ASL of the 8-bit code clears carry.
    entry=h('a20406867e688565c22029ff000a')+b'\x22'+START.to_bytes(3,'little')
    # Continue with TAX / table pointer / bank. Both dispatch arms restore
    # carry, N and Z, leaving A and X as on the native path. The taken BEQ
    # costs six extra clocks, so substitute SEP #20 for two NOPs there.
    code=h('aabf0098fd69009a85aae220a9fd85aca546c929f00d'
           '18eaeaa51e0910851e5c70ded8'
           '18e220a51e0910851e5c30d861')
    stop=START+len(code)
    check(len(entry)==18 and stop==0x61e260 and image[0x2ced8:0x2ceea]==
          h('a57a857ee67fe67f6885652007072230d861'),'Changed item return address')
    check(image[START:stop]==image[0x21e230:0x21e260]==r.rom_bytes()[0x21e230:0x21e260]
          and all(k.to_bytes(3,'little')not in image for k in range(START,stop)),
          'Existing item dispatch data or pointer')
    return [(0x2ced8,entry),(START,code)]


def apply(image):
    return guard.q.s.anise.join(image,image,edits(image))


def capture(image,root=ROOT,items=(1,2),workers=2):
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(lambda i:forest.capture(root,'forest',image,i,follow=True),items))


def verify(image,root=ROOT,items=(1,2)):
    for i in items:
        ref=b.parent.FINAL/'forest'/str(i)
        live=root/'forest'/str(i)
        check((live/'image.sha256').read_text().strip()==r.sha(image),'Unrelated forest image')
        def names(d):
            return {k.name for k in d.iterdir()if k.suffix in ('.png','.z','.bin','.json')}
        check(names(ref)==names(live) and {'95.bin','party.z','later.png'}<=names(ref),'Incomplete forest replay')
        for name in names(ref):
            check((live/name).read_bytes()==(ref/name).read_bytes(),'Changed forest item '+str(i)+' '+name)
    return len(items)


SHA='26970de53842f392852499b0b0e5894d7e1ad0712216fca167467c28f2b853c6'
CASES=((41,False),(41,True),(1,False),(219,False),(220,False),(42,False),(255,False),(45,True))


def snapshots(image):
    """Restore the same gameplay state, then vary only the display ID and destruction flag."""
    import ctypes
    import os
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    q=guard.q
    lib=q.n.th.loanne_gate.a.library()
    core=q.n.th.core
    keys=q.tape(image)
    state=(b.PROOF/'control'/'cpu61131.bin').read_bytes()
    records={case:[]for case in CASES}
    def press(t,route):
        index,j=divmod(t-1,23)
        item,broken=CASES[index]
        if j==0:
            check(lib.retro_unserialize(state,len(state)),'Invalid item checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if j==4:
            check(ctypes.string_at(ptr+0x946,1)==b'\x29' and ctypes.string_at(ptr+0x91c,1)==b'\0',
                  'Unexpected item before display')
            ctypes.c_uint8.from_address(ptr+0x946).value=item
            if broken:
                ctypes.c_uint8.from_address(ptr+0x91c).value|=2
        if j>=5:
            if j==14:
                check(ctypes.string_at(ptr+0x946,1)==bytes([item])and
                      ctypes.string_at(ptr+0x965,1)==bytes([20 if broken else 19]),'Wrong item notice')
            buf=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(buf,len(buf))and len(buf)==823407,'Missing processor state')
            records[item,broken].append(r.sha(buf.raw))
        button=keys[61131+j]
        return None if button==255 else button
    prev=Path.cwd()
    with TemporaryDirectory()as tmp,patch.dict(core.NATURAL,{'names':{}}),patch.object(core,'button',press),\
            patch.object(core,'natural_shots',return_value={23*len(CASES):'end'}):
        folder=Path(tmp)
        (folder/'test.sfc').write_bytes(image)
        try:
            os.chdir(folder)
            core.run(r.CORES/'snes9x_libretro.dylib',folder/'test.sfc',r.fills()['FF'],'names')
        finally:
            os.chdir(prev)
    return records


def assisted():
    before=snapshots(parent.read('story'))
    current=snapshots(parent.read())
    candidate=apply(parent.read())
    check(r.sha(candidate)==SHA,'Different item time trial')
    fixed=snapshots(candidate)
    for case,rows in fixed.items():
        expected=current if case[0]==41 else before
        check(len(rows)==18 and rows==expected[case],'Item timing drift for '+str(case))
    return sum(map(len,fixed.values()))
