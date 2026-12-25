"""Controller checks from power-on through the Pidona inn after 40D."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import core_boot as core, marjoram_intrusion as m, myules_pub as pub
from .remaster import check

ROOT=m.ROOT/'town'
REFERENCE=m.f.FINAL/'clue/edit/cold'
END=34700
STOPS=(11824,11900,14000,18000,19651,19776,22000,29000,34500)


def tape(trial):
    data=[None if x.split()[14]=='None'else int(x.split()[14])for x in
          (REFERENCE/'field.tsv').read_text().splitlines()]
    check(len(data)==END,'Incomplete reference')
    if trial:
        data[8420:8650]=[None]*230
        for t in (8459,8489,8519,8549,8599,8639):
            data[t:t+4]=[8]*4
        for t,k in m.town().items():
            data[t]=k
    return data


def worker(sha,mode):
    img=Path.cwd()/'test.sfc'
    check(m.r.sha(img.read_bytes())==sha and mode in ('control','trial'),'Wrong town trial')
    lib=pub.a.library()
    keys=tape(mode=='trial')
    def press(frame,_):
        t=frame-1
        if t>=9320:
            ram=ctypes.string_at(lib.retro_get_memory_data(2),131072)
            def view(lo,hi):
                return ram[lo:hi].hex()
            print(t,keys[t],view(0xd51b,0xd51d),view(0x78,0x7d),view(0xd9aa,0xd9ae),
                  m.r.sha(ram[0xf000:0xf500]),view(0x161,0x16f),view(0x1930,0x193c),view(0xd502,0xd506),
                  m.r.sha(ram[:0x161]+ram[0x16f:0x1930]+ram[0x193c:0xd502]+ram[0xd506:]),
                  m.r.sha(ram),file=log)
            if t in STOPS:
                state=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(state,len(state)),'No CPU state')
                data=state.raw
                start=data.index(b'SND:')+11
                size=int(data[start-7:start-1])
                print(t,m.r.sha(data[33:119]),m.r.sha(data[start:start+size]),file=cpu)
        return keys[t]
    frames={int(k):v for k,v in json.loads((REFERENCE/'core.json').read_text())['captures'].items()}
    with open('trace.tsv','w')as log,open('clock.tsv','w')as cpu,patch.object(core,'button',press),\
            patch.object(core,'natural_shots',return_value=frames):
        core.run(m.r.CORES/'snes9x_libretro.dylib',img,m.r.fills()['FF'],'field-katarina')


def record(folder,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    def run(mode,image):
        pub.h._capture(folder/mode,image,m.r.sha(image),mode,module='tools.marjoram_intrusion_town')
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,('control','trial'),(base,trial)))


if __name__=='__main__':
    worker(*sys.argv[1:])


def verify(folder=ROOT,*,candidate=m.JOINED):
    """Compare the entire replay. Keep residual text data separate from gameplay."""
    control,trial=(folder/name for name in ('control','trial'))
    rows=[]
    for path,sha in ((control,m.f.SHA),(trial,candidate)):
        check((path/'sha256.txt').read_text().strip()==sha,'Different field image')
        keys=tape(path==trial)
        lines=[row.split()for row in (path/'trace.tsv').read_text().splitlines()]
        check(len(lines)==END-9320 and all(len(x)==11 and int(x[0])==t and x[1]==str(keys[t])
              for t,x in enumerate(lines,9320)),'Incomplete field inputs')
        rows.append(lines)
        check(json.loads((path/'core.json').read_text())['frames']==END,'Short inn replay')
    samples=[(p/'clock.tsv').read_text().splitlines()for p in (control,trial)]
    check(samples[0]==samples[1] and tuple(int(x.split()[0])for x in samples[0])==STOPS,
          'CPU or sound timing drift')
    ref=[x.split()for x in(REFERENCE/'field.tsv').read_text().splitlines()]
    for t,(a,b) in enumerate(zip(*rows),9320):
        check(a[-1]==ref[t][12] and a[2]==b[2] and a[5]==b[5],f'Party or event drift at {t}')
        check(10039<=t<=10051 or a[4]==b[4],f'Changed position at {t}')
        if t>=11815:
            check(a[3]==b[3],'Unexpected event pointer')
        if t>=12033:
            check(a[9]==b[9],f'Unexpected RAM outside the dialogue buffers at {t}')
    files=set(REFERENCE.glob('*.png'))
    check(len(files)==12 and all((control/p.name).read_bytes()==p.read_bytes()==(trial/p.name).read_bytes()
          for p in files),'Different town pictures')
    return dict(ticks=END,party=len(rows[0]),after=END-12033,clock=len(STOPS),pictures=len(files))
