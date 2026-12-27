"""Positive and near-miss dispatches on a disposable Mesen fixture."""
import tempfile
import subprocess
from pathlib import Path
import os
from . import hibiscus_gates as gate
from .remaster import check

r=gate.r
OLD=((0xfb,0x1c58,0x1c72,0x43d,0),(0xfb,0x3408,0x3460,0x494,2),(0xfb,0x68e3,0x6924,0x532,0),
     (0xfc,0x3107,0x31d8,0xb40,0),(0xfc,0x3239,0x327d,0xb4b,0),(0xfc,0x55b5,0x5628,0x8f9,1))


def cases(info):
    yield from OLD
    for pos,lim,n,_,_,lo,hi in info['rows'].values():
        for b in range(256):
            yield b,pos,lim,n,lo
        for d in range(256):
            if d!=lo:
                yield 0xfc,pos,lim,n,d
        for delta in (-2,-1,1,2):
            yield 0xfc,pos+delta,lim,n,lo
            yield 0xfc,pos,lim+delta,n,lo
            yield 0xfc,pos,lim,n+delta,lo


def probe(folder,image,info,*,samples=None):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    rows=''.join(' '.join(map(str,row))+'\n'for row in (cases(info) if samples is None else samples))
    (folder/'cases.txt').write_text(rows)
    fixture=bytearray(image)
    for reset in (0xff00,0x40ff00):
        fixture[reset:reset+4]=gate.h('5c001cc0')
    init=gate.h('78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A0 A5 5A 6477 6479 647B 9C1BD5 4C 20 1C')
    fixture[0x1c00:0x1c00+len(init)]=init
    fixture[0x1c20:0x1c29]=gate.h('e220 a2b800 5c002254')
    for pos in (0x1c8c,0x542206,0x2095,0x1bdd,0x2285,0x1c7a):
        fixture[pos:pos+4]=gate.h('5c201cc0')
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        path=Path(tmp)/'probe.sfc'
        path.write_bytes(fixture)
        with (folder/'log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=45',path,r.TEST/'hibiscus_gates.lua'],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=65,check=True,
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)))
        check(path.read_bytes()==fixture,'Changed fixture')
    (folder/'sha256.txt').write_text(r.sha(image))


def verify(folder,image,info):
    check((folder/'sha256.txt').read_text().strip()==r.sha(image),'Different dispatch image')
    inputs=[tuple(map(int,s.split()))for s in (folder/'cases.txt').read_text().splitlines()]
    lines=(folder/'paths.tsv').read_text().splitlines()
    check(inputs==list(cases(info))and len(inputs)==len(lines),'Incomplete probe')
    check(lines[:6]==['C02095 53 6D20 6D7C 56','C02095 53 6464 6547 56','C02095 53 425B 4340 56',
                      'C02095 53 2800 2A6C 56','C02095 53 3400 3480 56','C02285 53 CA61 CC40 48'],
          'Changed original speaker dispatch')
    hits=0
    for (b,pc,lim,n,d),line in zip(inputs[len(OLD):],lines[len(OLD):]):
        where,x=(0x542206 if b==0x53 else 0xc01c8c),0xb8
        row=info['rows'].get(n)
        if b==0xfc and row and row[:2]==(pc,lim)and d in row[-2:]:
            b,pc,lim=0x4d,*row[3:5]
            where,x=(0xc02095,0x56)if n<0x910 else(0xc01bdd,0xb8)
            hits+=1
        check(line==f'{where:06X} {b:02X} {pc:04X} {lim:04X} {x:02X}','Wrong selector path '+line)
    check(hits==12,'Wrong active gate count')
    return dict(probes=len(lines),active=hits,legacy=len(OLD))
