"""Exercise the new town-name gate independently of the opening route."""
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from . import aster_sinon as s
from .remaster import check

r,h=s.r,s.h


def cases():
    for cur in range(0xd56e,0xd571):
        row=[0x4f,1,0x47b,0x86f1,0x8713,cur,0xd570,0x7e,0x8d,0x9a,0xae]
        for bank in range(256):
            yield [bank,*row[1:]]
        for idx in range(1,len(row)):
            for delta in (-1,1):
                test=row.copy()
                test[idx]+=delta
                if not(idx==5 and 0xd56e<=test[idx]<=0xd570):
                    yield test


def fixture(path,cart):
    path.mkdir(parents=True)
    (path/'cases.txt').write_text(''.join(' '.join(map(str,row))+'\n'for row in cases()))
    b=bytearray(cart)
    for reset in (0xff00,0x40ff00):
        b[reset:reset+4]=h('5c001cc0')
    init=h('7818fba97e48abc230a2ff1f9a4c201c')
    b[0x1c00:0x1c00+len(init)]=init
    code=h('e220 ad1fd5 5c002154')
    b[0x1c20:0x1c20+len(code)]=code
    for stop in (0x532c00,0x556007,0x3a5b90,0x3a5cac):
        b[stop:stop+4]=h('5c201cc0')
    with TemporaryDirectory(dir=path)as temp:
        rom=Path(temp)/'test.sfc'
        rom.write_bytes(b)
        with (path/'log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=45',rom,r.TEST/'aster_sinon.lua'],
                           env=dict(os.environ,HOME=temp,RS_OUT=str(path)),cwd=temp,stdout=log,
                           stderr=subprocess.STDOUT,timeout=55,check=True)
    (path/'sha256.txt').write_text(r.sha(cart))


def verify(root,sha=s.SHA):
    times=[]
    expected=list(cases())
    masks=s.name_window.default_masks(s.LINES[1],s.batch.FONT,6)[-192:]
    for trial,label,digest in ((False,'before',s.a.SHA),(True,'after',sha)):
        path=root/label
        check((path/'sha256.txt').read_text()==digest,'Unexpected probe')
        check([[int(v)for v in line.split()]for line in (path/'cases.txt').read_text().splitlines()]==expected,
              'Changed guard samples')
        check((path/'masks.bin').read_bytes()==(masks if trial else b''),'Incorrect place masks')
        rows=(path/'timing.tsv').read_text().splitlines()
        check(len(rows)==len(expected),'Incomplete mask sweep')
        ticks=[]
        for i,(row,line)in enumerate(zip(expected,rows)):
            b,depth,n,pc,end,cur,lim,bank,x,y,z=row
            hit=trial and row==[0x4f,1,0x47b,0x86f1,0x8713,cur,0xd570,0x7e,0x8d,0x9a,0xae]and 0xd56e<=cur<=0xd570
            target='FA5CAC'if hit else {0x53:'532C00',0x55:'556007'}.get(b,'FA5B90')
            check(line.split()[:2]==[target,'0'if hit or b==0x53 else'32'],'Wrong continuation '+line)
            ticks.append(int(line.split()[2]))
            if trial and b!=0x4f:
                check(ticks[-1]-times[0][i]in (-40,0,40),'Changed legacy clock '+line)
        times.append(ticks)
    return dict(samples=len(expected),active=3,legacy=765)


if __name__=='__main__':
    fixture(s.FINAL/'before',s.a.read())
    fixture(s.FINAL/'after',s.build(s.a.read()))
    print(verify(s.FINAL))
