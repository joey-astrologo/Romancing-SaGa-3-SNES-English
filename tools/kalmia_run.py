"""Play from power-on through Robin's square and the first backup battle."""
import ctypes
import json
import sys

from . import kalmia as k, freesia_run as f, cumin_walk as c
from .remaster import check

r,ROOT=k.r,k.ROOT/'final'
SHA='9f2c09d4a2954c0150f2f3cdf8c0062bf2648e493b8f835f59480d840ec47155'
LO=40820
EXTRA=(41460,41610,44640,46206,46282,46935)
TAPS=tuple(range(41300,50200,230))
BATTLE=(50710,51500,52400,53300)
PANELS=(41430,41590,41740,41970,42200,42430,42660,42890,43132,43350,43580,44630,44730,44960,
        45880,46110,46198,46270,46340,46570,46800,46920,47030,47260,47490,47950,48180,48264,
        48870,49100,49330,49560,50020)
BASE={41430:41510,41590:41740,41740:41878,44630:44730,46198:46340,46270:46340,46920:47030}
VOICES={f'voice{i}':i for i in range(8)if i!=6}


def tape(english,role=6):
    data=bytearray(f.route(True)[:39632])
    data.extend(b'\xff'*(54350-len(data)))
    for key,start,stop in ((5,39632,39900),(7,39910,40020),(4,40040,40330),(7,40340,40420),
                           (4,40430,40530),(4,40750,40810),(5,40850,41050)):
        data[start:stop]=bytes([key])*(stop-start)
    taps=set(TAPS)
    if english:
        taps.remove(41530)
        taps.update(EXTRA)
        if role in (1,2):
            taps.add(42580)
    # Same attacks on both images, including the original defeat.
    for tick in sorted(taps)+list(range(50270,54160,12)):
        data[tick:tick+3]=bytes([8])*3
    return bytes(data)


def inputs(case,english):
    data=tape(english,VOICES.get(case,6))
    if case=='cold':
        words=list(PANELS)if english else sorted({BASE.get(n,n)for n in PANELS})
        return data,[LO,*words,*BATTLE]
    if case in VOICES:
        pages=[42565]if english and VOICES[case] in (1,2)else[]
        return data[:50200],[*pages,42660,50020]
    check(case in ('early','late'),'Unknown button schedule')
    data=bytearray(data[:42700])
    if case=='early':
        if english:
            data[41760:41763]=b'\xff'*3
            data[41648]=8
        shots=[41644,41740,41970,42430]
    else:
        data[41760:41760]=bytes([255])*300
        shots=[42040,42270,42730]
    return bytes(data),shots


def cold(root,cart,english=True):
    data,shots=inputs('cold',english)
    c.capture(root/('trial'if english else 'base'),cart,data,shots,ram=shots,checkpoints=[LO])


def more(root,cart,english,case):
    key='trial'if english else 'base'
    state=root/key/f's{LO}.bin'
    data,shots=inputs(case,english)
    d=root/case/key
    if case not in VOICES:
        c.capture(d,cart,data,shots,state=state,ram=shots)
        return
    path=d.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(data)
    opts=dict(lo=LO,state=str(state.resolve()),shots=shots+[len(data)],ram=shots,checkpoints=[],
              sha=r.sha(data),role=VOICES[case])
    c.road.g.h._capture(d,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.kalmia_run')


def record(root,base,trial):
    check(k.build(base)==trial,'Different Kalmia image')
    for english,cart in enumerate((base,trial)):
        cold(root,cart,english)
        for case in (*VOICES,'early','late'):
            more(root,cart,english,case)


if __name__=='__main__':
    role=json.loads(sys.argv[3])['role']
    def before(n,ptr):
        if n==LO:
            check(ctypes.string_at(ptr+0xf4be,1)==b'\x06','Wrong initial voice')
            ctypes.memmove(ptr+0xf4be,bytes([role]),1)
    c.worker(*sys.argv[1:],before_sample=before)


def pulses(root,recordings,base,trial):
    """Probe one-frame presses on the first three poll frames of each pause."""
    for label,pc,cart in [('trial',41646,trial),('base',41563,base)]:
        for tick in range(pc,pc+3):
            folder=root/label/f'a{tick}'
            data=bytearray(tape(label=='trial')[:41745])
            data[tick]=8
            c.capture(folder,cart,bytes(data),state=recordings/label/f's{LO}.bin',ram=[41740])
