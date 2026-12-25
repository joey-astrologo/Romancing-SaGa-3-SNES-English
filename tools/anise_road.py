"""Leonid's cave lead and the family reunion on the controller route to Pidona."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from . import thomas_pidona as t, clove, clove_actions, snow_leonid as castle
from .remaster import check

r,g,a,core=t.r,t.loanne_gate,t.loanne_gate.a,t.core
ROOT=r.WORK/'anise-road/replay'
WINDOWS={'hint':(75176,75700),'family':(122870,123450),'report':(109130,109560),'snow':(75176,100301),'end':(122870,t.STOP)}
SHOTS=(75176,75352,75418,75482,75669,75700,84000,84987,100301,109295,109481,109560,
       122920,123027,123047,123058,123085,123309,123450,126601,135415,t.STOP)
RAM=set(t.RAM)|{hi-1 for lo,hi in WINDOWS.values()}


def parent():
    return clove.read(root=clove.FINAL)


def readable(original):
    # Let the last page finish on both cartridges before confirming.
    buttons=bytearray(original)
    buttons[123059:123062]=bytes([255])*3
    # Wait below the door for the pedestrian to clear the entrance.
    buttons[131246:131520]=bytes([255])*274
    buttons[131520:131820]=bytes([core.UP])*300
    buttons[131820:131823]=bytes([core.A])*3
    buttons[131994:131997]=bytes([core.A])*3
    return bytes(buttons)


def worker(digest,mode,checkpoint):
    lib=a.library()
    keys=t.tape()
    image=Path.cwd()/'test.sfc'
    check(r.sha(image.read_bytes())==digest and r.sha(keys)==t.TAPE,'Unexpected Anise source')
    if mode.startswith('read-'):
        keys=readable(keys)
        mode=mode[5:]
    check(mode in WINDOWS or mode in ('full','base'),'Unknown route mode')
    lo,hi=WINDOWS[mode] if mode in WINDOWS else (0,t.STOP)
    def press(frame,hero):
        tick=lo+frame-1
        if lo and tick==lo:
            raw=Path(checkpoint).read_bytes()
            check(lib.retro_unserialize(raw,len(raw)),'Wrong state')
        if mode=='base' and tick in {m for m,n in WINDOWS.values()}:
            state=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(state,len(state)),'Cannot save')
            Path(f's{tick}.bin').write_bytes(state.raw)
        ptr=lib.retro_get_memory_data(2)
        ram=ctypes.string_at(ptr,0x20000)
        if tick in RAM:
            Path(f'w{tick}.bin').write_bytes(ram)
        def val(addr,n=2):
            return int.from_bytes(ram[addr:addr+n],'little')
        print(tick,f'{val(0xd51b):03X}',f'{val(0xd0a7):03X}',val(0xd9aa),val(0xd9ac),
              f'{val(0x78,3):06X}',f'{val(0x7b):04X}',val(0x76,1),val(0x77,1),
              val(0x914),val(0xf30a,4),val(0xf31a),r.sha(ram[0xf000:0xf500]),r.sha(ram),keys[tick],file=log)
        return None if keys[tick]==255 else keys[tick]
    shots={i-lo:f't{i}' for i in SHOTS if lo<i<=hi}
    check(max(shots)==hi-lo,'Missing end frame')
    with open('field.tsv','w') as log,patch.object(core,'button',press),patch.dict(core.NATURAL,{'field-thomas':shots}):
        core.run(r.CORES/'snes9x_libretro.dylib',image,r.fills()['FF'],'field-thomas')


def record(folder,image,mode='full'):
    key=mode.removeprefix('read-')
    path=ROOT/'base'/f's{WINDOWS[key][0]}.bin' if key in WINDOWS else ''
    g.h._capture(folder,image,r.sha(image),mode,str(path),module='tools.anise_road')

# Keep the pending Pidona district, inn and gate allocations free.
PAGES={
    0x4e1:(46082,0x535640,0x535800,(
        ('Ah, perhaps you are looking for','something to whet your','adventuring appetite.'),
        ('I recall rumors of a cave north of town','that may hold some hidden treasure.'),
        ("I've not been one to sully my hands",'with such filth, but it could prove a','pleasant distraction for you.'))),
    0x4cc:(58223,0x536078,0x536200,(
        ('Your grandfather and mine were','brothers...which I believe makes us','second cousins.'),
        ("Well, maybe I didn't get the nomenclature",'straight, but the point is that we are',
         'family, so please make yourself at home.')))
}


def event(base,ev,padding=()):
    import re
    line,start,end,pages=PAGES[ev]
    orig=r.rom_bytes()
    text=t.source()[line]
    check('⏸\n'.join(' '.join(lines) for lines in pages)+'⏸'==text,'Steam dialogue changed')
    lo,hi,digest=t.SCRIPTS[ev]
    before=base[lo:hi]
    check(r.sha(before)==digest,'Changed native scene')
    mask=0x540000+(start&65535)//8
    check(base[start:end]==orig[start-0x400000:end-0x400000]
          and not any(base[mask:mask+(end-start)//8]),'Occupied event mirror or marks')
    for data in (orig,base):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x53))',data,re.S):
            check(not start<=int.from_bytes(m[1],'little')<end,'Possible event reference')
    for k in range(3072):
        left,bank,right=a.event_direct.SLOT.unpack_from(base,g.f.TABLE+k*5)
        check(bank!=83 or (0x530000|left)>=end or (0x530000|right)<start,'Occupied event slot')
    slot=g.f.TABLE+5*ev
    check(base[slot:slot+5]==bytes(5),'Previously translated event')
    data=bytearray(base[lo:t.MATCHES[line]])
    marks=[]
    pauses=[]
    for i,lines in enumerate(pages):
        for j,row in enumerate(lines):
            if (i or j) and count<14:
                data.append(0x24)
            blocks=castle.encode(row)
            count=len(blocks)
            for block in blocks:
                marks.append(start+len(data))
                data.extend(block)
        if ev==0x4cc or i<2:
            if padding:
                data.extend(padding[i])
            pauses.append(start+len(data))
            data.append(0x2c)
    tail=bytes.fromhex('351482' if ev==0x4e1 else '2a3333cc4e084000030b3511892e118a')
    check(before.endswith(tail),'Wrong quest transition')
    if ev==0x4e1:
        data.extend(bytes.fromhex('2b01'))
    data.extend(tail)
    limit=start+len(data)
    check(limit<end,f'Event overflow {ev:X} {len(data)} vs {end-start}')
    bits=bytearray((end-start)//8)
    for pos in marks:
        k,b=divmod(pos-start,8)
        bits[k]|=1<<b
    return dict(edits=[(start,bytes(data)+b'\0'),(mask,bytes(bits)),(slot,castle.slot_data(start,limit))],
                pauses=pauses,marks=marks,events={ev:(start,limit)})


def build(base,events=PAGES):
    return clove.s.redwood.yew.join(base,base,[edit for ev in events for edit in event(base,ev)['edits']])


def images():
    from . import anise_peck
    base=parent()
    join=clove.s.redwood.yew.join
    titles=anise_peck.combined_edits(base)
    script=[item for ev in PAGES for item in event(base,ev)['edits']]
    trial=join(base,base,titles+script)
    dialogue=build(base)
    names=anise_peck.apply(clove_actions.aligned(base))
    check(trial==join(dialogue,base,titles)==join(names,base,script),'Changed Anise merge order')
    return dict(test=trial,dialogue=dialogue,names=names)


def routing(root,image):
    from . import throne_promise as probe
    base=parent()
    events={}
    points=set(probe.x.markers(base))
    for ev in PAGES:
        info=event(base,ev)
        events.update(info['events'])
        check(points.isdisjoint(info['marks']),'Overlapping scripts')
        points.update(info['marks'])
    with patch.object(probe,'compile_event',return_value=dict(events=events,bits=sorted(points))):
        return probe.verify_probes(root,base,image)


if __name__=='__main__':
    worker(*sys.argv[1:])
