"""Probe both Thomas growth sites using identical assisted Snes9x RAM inputs."""
import ctypes
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from . import coriander_growth_guard as guard, gain_linden as skill
from .remaster import check

b,g,r=guard.b,guard.g,guard.r
ROOT=guard.ROOT/'matrix'
STARTS=(57801,61101,104675)
# Each fixture begins from the already recorded Japanese panel. Vary only
# dispatch inputs, not the underlying award or the controller schedule.
ACTORS=tuple(0x153d+15*n for n in range(6))
POSITIONS=((16,5),(12,21),(14,21),(14,5),(14,13),(18,17))
CASES=tuple((site,actor,col,row,selector)for actor in ACTORS for col,row in POSITIONS
            for site in ((0 if row==5 else 2),1)for selector in range(2 if site==1 else 11))
TICKS=13
MATCHES={(0,16,5,3),(1,14,21,0),(2,12,21,2)}


def matches(case):
    site,_,col,row,selector=case
    return (site,col,row,selector)in MATCHES


def _set(ptr,case):
    site,actor,col,row,selector=case
    if site<2:
        # FE:A511 saves row and column before creating the frame, then
        # restores them. Match this one saved pair to the requested window.
        addr,previous=((0x1f60,b'\x05\x10'),(0x1f63,b'\x15\x0e'))[site]
        check(ctypes.string_at(ptr+addr,2)==previous,'Wrong saved frame origin')
        ctypes.memmove(ptr+addr,bytes((row,col)),2)
    for addr,data in ((0x93d,bytes([selector])),(0x97a,bytes((col,row))),(0x97e,bytes((col,row))),
                      (0x980,bytes([9 if site==1 else skill.CELLS[selector]])),(0x99e,actor.to_bytes(2,'little'))):
        ctypes.memmove(ptr+addr,data,len(data))


def samples(image,cases=CASES):
    q=b.q
    core=q.n.th.core
    lib=q.n.th.loanne_gate.a.library()
    tape=q.tape(image)
    states=[(g.ROOT/'second/control'/f'cpu{t}.bin').read_bytes() for t in STARTS]
    check(all(s==(g.ROOT/'second/trial'/f'cpu{t}.bin').read_bytes()for t,s in zip(STARTS,states)),
          'Unpaired growth checkpoint')
    out=[[]for _ in cases]
    def press(t,route):
        index,j=divmod(t-1,TICKS)
        case=cases[index]
        site,actor,col,row,selector=case
        if j==0:
            state=states[site]
            check(lib.retro_unserialize(state,len(state)),'Failed to restore growth checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if j==6:
            _set(ptr,case)
        if j>=7:
            raw=ctypes.string_at(ptr,131072)
            if j==9:
                check(raw[0x97a:0x97c]==bytes((col,row)) and raw[0x93d]==selector and
                      raw[0x99e:0x9a0]==actor.to_bytes(2,'little')and raw[0x9aa:0x9ad]==b'\x5e\x9a\xfd'
                      and raw[0x965]==0x11,'Unexpected dispatch result for '+str(case))
            buf=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(buf,len(buf))and len(buf)==823407,'Invalid growth snapshot')
            whole=buf.raw
            out[index].append((r.sha(whole),r.sha(whole[:300]),r.sha(raw)))
        button=tape[STARTS[site]+j]
        return None if button==255 else button
    here=Path.cwd()
    with TemporaryDirectory()as tmp,patch.dict(core.NATURAL,{'names':{}}),patch.object(core,'button',press),\
            patch.object(core,'natural_shots',return_value={TICKS*len(cases):'end'}):
        folder=Path(tmp)
        (folder/'test.sfc').write_bytes(image)
        try:
            os.chdir(folder)
            core.run(r.CORES/'snes9x_libretro.dylib',folder/'test.sfc',r.fills()['FF'],'names')
        finally:
            os.chdir(here)
    check(all(len(v)==6 for v in out),'Incomplete sample count')
    return out


def record(root,control,layout):
    before=g.apply(control,layout)
    after=guard.apply(control,layout)
    root.mkdir(parents=True,exist_ok=True)
    for name,img in (('control',control),('first',before),('trial',after)):
        payload=dict(sha=r.sha(img),cases=CASES,states=samples(img))
        (root/(name+'.json')).write_text(json.dumps(payload)+'\n')


PINS={
    'A':('6880104bcc2ac032911e93503c8149557aaa9accb9d61a18eea7e8bc3af21426',
         'f39795092699b6b02d01e33296395fc35de44f09cbc895205dac54f1e9ae9dcc',
         '3ee267a22cd8db408a90ef52456641461965a2e9a399d550f48255868a77ebf0'),
    'B':('6880104bcc2ac032911e93503c8149557aaa9accb9d61a18eea7e8bc3af21426',
         '8ac7bd5e6f8c306454b5acd36fba62849ef68626d8203a4c0566281710721a8f',
         'fb4e4e12f28f39301257f0ede2ea302c30c3fcba7498f1a4b4de491fd058a037'),
}


def verify(root,control,layout):
    """Require the full control state on every miss and the translated state on every hit."""
    pins=PINS[layout] if r.sha(control)==g.clock.SHA else (None,)*3
    matrix=[]
    for label,img,pin in zip(('control','first','trial'),(control,g.apply(control,layout),guard.apply(control,layout)),pins):
        raw=(root/(label+'.json')).read_bytes()
        payload=json.loads(raw)
        check((pin is None or r.sha(raw)==pin)and payload['sha']==r.sha(img)and
              tuple(map(tuple,payload['cases']))==CASES,'Different growth matrix '+label)
        states=payload['states']
        check(len(states)==len(CASES)and all(len(z)==6 and all(len(a)==3 and
              all(len(k)==64 for k in a)for a in z)for z in states),'Incomplete full state records')
        matrix.append(states)
    changed=full=cpu=mem=0
    for case,origin,old,new in zip(CASES,*matrix):
        if matches(case):
            check(new==old and new!=origin,'Changed translated state for '+str(case))
            continue
        check(new==origin,'Different fallback state for '+str(case))
        changed+=int(origin!=old)
        full+=sum(x[0]!=y[0]for x,y in zip(origin,old))
        cpu+=sum(x[1]!=y[1]for x,y in zip(origin,old))
        mem+=sum(x[2]!=y[2]for x,y in zip(origin,old))
    check((changed,full,cpu,mem)==(204,1206,1206,702),'Unexpected first-gate fingerprint')
    return dict(layout=layout,cases=len(CASES),actors=len(ACTORS),positions=len(POSITIONS),skills=11,
                pools=2,translated=18,fallback=450,states=len(CASES)*6,corrected=changed,
                cpu_differences_before=cpu,ram_differences_before=mem,incorrect_fallbacks=0)


def standalone(layout):
    return verify(ROOT/layout,g.parent(),layout)
