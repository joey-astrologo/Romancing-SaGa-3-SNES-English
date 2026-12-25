"""Long Katarina route. Controller input only, through Myules and Pidona."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import core_boot as core, oregano_escape as scene, myules_pub as pub
from .remaster import check

r=scene.r
ROOT=scene.ROOT/'inn'
REFERENCE=scene.o.FINAL/'clue/edit/cold'
END=34700
STOPS=(14000,18000,19651,19776,22000,29000,34500)


def town():
    """Only the B59 advance changes, six ticks earlier at the same visible pause."""
    return {**dict.fromkeys(range(12299,12303)),**dict.fromkeys(range(12293,12297),8)}


def tape(trial):
    data=[None if x.split()[14]=='None'else int(x.split()[14])
          for x in (REFERENCE/'field.tsv').read_text().splitlines()]
    check(len(data)==END and data[12293:12303]==[None]*6+[8]*4,'Different Myules control')
    if trial:
        for k,v in town().items():
            data[k]=v
    return data


def worker(sha,mode):
    img=Path.cwd()/'test.sfc'
    check(r.sha(img.read_bytes())==sha and mode in ('control','trial'),'Wrong town trial')
    lib=pub.a.library()
    keys=tape(mode=='trial')
    def press(frame,_):
        t=frame-1
        if t>=11122:
            ram=ctypes.string_at(lib.retro_get_memory_data(2),131072)
            def view(lo,hi):
                return ram[lo:hi].hex()
            if t in (11122,11821,11822,11824):
                Path(f'gear{t}.bin').write_bytes(ram[0xf319:0xf31a]+ram[0xf047:0xf04f]+ram[0xf32a:0xf46a])
            print(t,keys[t],view(0xd51b,0xd51d),view(0x78,0x7d),view(0xd9aa,0xd9ae),
                  r.sha(ram[0xf000:0xf500]),ram[0x76],r.sha(ram),file=log)
            if t in STOPS:
                state=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(state,len(state)),'No CPU state')
                data=state.raw
                start=data.index(b'SND:')+11
                size=int(data[start-7:start-1])
                print(t,r.sha(data[33:119]),r.sha(data[start:start+size]),file=cpu)
                Path(f't{t}.ram').write_bytes(ram)
        return keys[t]
    frames={int(k):v for k,v in json.loads((REFERENCE/'core.json').read_text())['captures'].items()}
    frames[12293]='wait'
    with open('trace.tsv','w')as log,open('clock.tsv','w')as cpu,patch.object(core,'button',press),\
            patch.object(core,'natural_shots',return_value=frames):
        core.run(r.CORES/'snes9x_libretro.dylib',img,r.fills()['FF'],'field-katarina')


def record(folder,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    def run(mode,image):
        pub.h._capture(folder/mode,image,r.sha(image),mode,module='tools.oregano_escape_town')
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,('control','trial'),(base,trial)))


if __name__=='__main__':
    worker(*sys.argv[1:])


def verify(folder,base,trial):
    """Check the restore command, traversal and the first contact with Tatyana."""
    check(r.sha(base)==scene.o.SHA,'Different town control')
    ref=[x.split()for x in(REFERENCE/'field.tsv').read_text().splitlines()]
    rows=[]
    control,test=folder/'control',folder/'trial'
    stamps=('1a3cd2d559706a2621598c348d7fad503d446b2411303f480e89212a8b562de0',
            '34bda83bcc63043e4cc75fbbb7fc8ed71286b13fae56ff0dd021d9ce6529c204')
    for path,cart,stamp in zip((control,test),(base,trial),stamps):
        check((path/'sha256.txt').read_text().strip()==r.sha(cart),'Different field image')
        keys=tape(path==test)
        data=(path/'trace.tsv').read_bytes()
        runs=[line.split() for line in data.decode().splitlines()]
        check(len(runs)==END-11122 and all(len(x)==8 and int(x[0])==t and x[1]==str(keys[t])
              for t,x in enumerate(runs,11122)),'Incomplete field inputs')
        check(r.sha(data)==stamp and json.loads((path/'core.json').read_text())['frames']==END,
              'Different town recording')
        rows.append(runs)
        pos=int.from_bytes(bytes.fromhex(runs[11821-11122][3])[:3],'little')
        if pos>=0xc00000:
            pos-=0xc00000
        check(cart[pos:pos+2]==bytes.fromhex('4f27'),'Expected restore command')
        for t in (11122,11821,11822,11824):
            gear=(path/f'gear{t}.bin').read_bytes()
            store=bytearray(256)
            for i in (52,144,169,192)+((0,5,20)if t<11822 else ()):
                store[i]=1
            bag=bytes.fromhex('ff00ff00f1'if t<11822 else '05011401f1000001').ljust(64,b'\0')
            check(gear==b'\1'+bytes([255])*8+bag+store,'Changed transfer of stored equipment')
    samples=[(p/'clock.tsv').read_text().splitlines()for p in (control,test)]
    check(samples[0]==samples[1] and tuple(int(x.split()[0])for x in samples[0])==STOPS,
          'CPU or sound timing drift')
    for t,(a,b) in enumerate(zip(*rows),11122):
        check(a[-1]==ref[t][12] and a[2]==b[2] and a[4:7]==b[4:7],f'Event, position or party drift at {t}')
        if 18859<=t<=18868:
            check((a[3],b[3],a[6])==('280e53280e','96d35396d3','0'),'Wrong inactive return')
        elif t>=11824 and not 12295<=t<=13725:
            check(a[3]==b[3],f'Unexpected pointer at {t}')
        if t==12293:
            check(a[3]=='7e53556f5b' and a[1]=='None' and b[1]=='8','Different B59 wait')
        if t==19651:
            check(a[2:4]==['be08','0459533a59'],'Missed Tatyana')
        if t>=23290:
            check(a[-1]==b[-1],f'WRAM at {t}')
    files=set(REFERENCE.glob('*.png'))
    check(len(files)==12 and all((control/p.name).read_bytes()==p.read_bytes()==(test/p.name).read_bytes()
          for p in files) and (control/'wait.png').read_bytes()==(test/'wait.png').read_bytes(),
          'Different B59 or town pictures')
    return dict(ticks=END,party=END-11122,clock=len(STOPS),pictures=len(files)+1,
                restore=11822,contact=19651,identical=END-23290)
