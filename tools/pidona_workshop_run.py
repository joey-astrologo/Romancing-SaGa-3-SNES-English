"""Workshop controller and assisted branch replays from Kalmia."""
import ctypes
import json
import sys
from pathlib import Path
from . import pidona_workshop as w, kalmia_probes as probes
from .remaster import check

r,t=w.r,w.t
c=t.c
ROOT=w.ROOT/'final'
SHA='cc177ac2af411bb903fcd291353d381e62f3cdb00a29761f201617a4a0f0d59f'
STEPS=((4,25209,25453),(5,25524,25542),(6,25559,25667),(4,25674,25774),
       (6,25969,26300),(4,26307,26580),(6,26581,26826),(5,26828,27012),
       (6,27014,27151),(4,27155,27280),(4,27400,27442),(7,27455,27537),
       (7,27550,27563),(4,27580,27635),(7,27670,27688),(4,27702,27768),(6,27787,27829))
VOICES={f'voice{i}':i for i in range(8)if i!=6}
PIRATES={'herman':0xf48d,'black':0xf48f}
EXTRA=(30360,31000)
CHECKPOINTS=(28600,31150,32010)
VOICED=(28828,29148,29308,31388,32188,32348,32668)


def inputs(key='cold',english=True):
    lo,end=0,32830
    shots=[25200,27145,27395,27820,28411,32760,*range(28348,32669,160)]
    taps=[*range(28360,32681,160)]
    if english:
        taps.extend(EXTRA)
        shots.extend((30345,30985))
    if key in VOICES:
        lo,shots=28600,list(VOICED)
    elif key in PIRATES:
        lo,end=32010,33340
        shots=[32188,32348,32668,32828,32988,33148,33300]
        taps.extend((32840,33000,33160))
        if english:
            shots.append(32110)
            taps.append(32120)
    elif key=='decline':
        lo,end,shots,taps=31150,32200,[31228,31400,31600,32000],[31240]
    elif key=='slow':
        lo,end,shots=28600,33130,[30588,30645,31285,31528,32968,33060]
        taps=[v+(300 if v>=30360 else 0)for v in taps]
    else:
        check(key=='cold','Bad branch')
    data=bytearray(t.f.route(True)[:25200])
    data.extend(bytes([255])*(end-len(data)))
    for button,start,stop in STEPS:
        data[start:stop]=bytes([button])*(stop-start)
    for target in taps:
        data[target:target+3]=bytes([8])*3
    if key=='decline':
        data[31180:31183]=bytes([5])*3
    return lo,bytes(data),sorted(shots)


def record(root,cart,english=True,key='cold'):
    lo,tape,shots=inputs(key,english)
    folder=root/('trial'if english else'base')
    if key=='cold':
        c.capture(folder,cart,tape,shots,checkpoints=CHECKPOINTS,ram=shots)
        return
    state=folder/f's{lo}.bin'
    target=root/key/folder.name
    if key not in VOICES and key not in PIRATES:
        c.capture(target,cart,tape,shots,state=state,ram=shots)
        return
    path=target.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(target,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.pidona_workshop_run')


if __name__=='__main__':
    opts=json.loads(sys.argv[3])
    key=opts['key']
    def before(tick,ptr):
        if tick==opts['lo']:
            if key in VOICES:
                at,old,new=0xf4be,6,VOICES[key]
            else:
                at,old,new=PIRATES[key],0x10 if key=="black"else 0,0xa0
            check(ctypes.string_at(ptr+at,1)==bytes([old]),'Wrong starting flag')
            ctypes.memmove(ptr+at,bytes([new]),1)
    c.worker(*sys.argv[1:],before_sample=before)


def name_probe(folder,image):
    import os
    import subprocess
    import tempfile
    folder=folder.resolve()
    folder.mkdir(parents=True)
    cart=bytearray(image)
    for reset in (0xff00,0x40ff00):
        cart[reset:reset+4]=w.h('5c001cc0')
    for address,raw in [(0x1c00,'7818fba97e48abc230a2ff1f9aa25aa5a0a55a4c201c'),
                        (0x1c20,'e2205c006055'),(0x3a5b90,'5c201cc0'),(0x3a5cac,'5c201cc0')]:
        cart[address:address+len(raw)//2]=w.h(raw)
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        target=Path(tmp)/'test.sfc'
        target.write_bytes(cart)
        with (folder/'run.log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=40',target,r.TEST/'pidona_workshop.lua'],
                           cwd=tmp,env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)),stdout=log,
                           stderr=subprocess.STDOUT,check=True,timeout=50)
    (folder/'sha256.txt').write_text(r.sha(image))
