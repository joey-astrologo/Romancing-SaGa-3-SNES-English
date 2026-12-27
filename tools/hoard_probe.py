"""Exercise the installed FD reader with the complete inventory in Mesen."""
import tempfile,subprocess,os
from pathlib import Path
from . import hoard as u,residents_check
from .remaster import check

r,h=u.r,u.h


def cases(cart):
    for i in u.ITEMS+u.MONEY:
        a,b=residents_check.bounds(cart,i)
        bank,limit=a>>16,b&65535
        tags={0x801:'@',0xb55:'%',0xb56:'#%'}.get(i,'^')
        for tag in tags:
            pc=(cart.index(u.MARKS[tag],a,b)+1)&65535
            if tag=='^':
                yield from numbers(bank,pc,limit)
            else:
                for value in range(256):
                    text=u.substitute(tag,value) if value<255 else ''
                    for j,c in enumerate(text):
                        yield (bank,pc,limit,value,8+j),f'67A2A2 {pc-1:04X} {9+j} {u.batch.CODES[c]}'
                    yield (bank,pc,limit,value,8+len(text)),f'67A282 {pc+1:04X} {8+len(text)} 255'
        for z,pos,end in [(bank,pc,limit+1),(bank,pc,limit-1),(bank,a&65535,limit),
                          (bank,limit,limit),(bank^1,pc,limit)]:
            yield (z,pos,end,1,8),f'67A2A2 {pos:04X} 8 125'
    yield from numbers(0x75,0xef59,0xf5f0)


def numbers(bank,pc,end):
    for n in (0,1,9,10,99,100,255,256,999,1000,9999,10000,10239,10240,65535):
        for j,c in enumerate(str(n)):
            y=13-len(str(n))+j
            new=8 if y==12 else y+1
            yield (bank,pc,end,n,y if j else 8),f'67A2A2 {pc-int(new!=8):04X} {new} {u.batch.CODES[c]}'


def proof(cart,*,capture=False):
    return replay(cart,u.folder(cart,'probes'),cases(cart),capture=capture)


def replay(cart,folder,samples,*,capture=False):
    rows,expected=zip(*samples)
    inputs=''.join(' '.join(map(str,row))+'\n'for row in rows)
    if capture:
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'cases.txt').write_text(inputs)
        fixture=bytearray(cart)
        for reset in (0xff00,0x40ff00):
            fixture[reset:reset+4]=h('5c001cc0')
        init=h('78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A 4C 20 1C')
        fixture[0x1c00:0x1c00+len(init)]=init
        fixture[0x1c20:0x1c26]=h('a470 5c08f675')
        for pos in (0x67a282,0x67a2a2):
            fixture[pos:pos+4]=h('5c201cc0')
        with tempfile.TemporaryDirectory(dir=folder)as tmp:
            path=Path(tmp)/'probe.sfc'
            path.write_bytes(fixture)
            with (folder/'log').open('w')as log:
                subprocess.run([r.MESEN,'--testrunner','--timeout=45',path,r.TEST/'hoard.lua'],
                               cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=65,check=True,
                               env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)))
            check(path.read_bytes()==fixture,'Changed fixture')
        (folder/'sha256.txt').write_text(r.sha(cart))
    check((folder/'sha256.txt').read_text()==r.sha(cart) and (folder/'cases.txt').read_text()==inputs,'Probe inputs')
    actual=(folder/'paths.tsv').read_text().splitlines()
    check(len(actual)==len(expected),'Incomplete FD probes')
    for row,x,y in zip(rows,actual,expected):
        check(x==y,f'FD probe {row} {x} / {y}')
    return len(expected)
