"""Check the live-name branch independently of the scene and test every bank 4F offset."""
from . import primula_check as pc, hibiscus_shadow_probe as doors, crocus_sisters as s
from .remaster import check

r=pc.r
ROOT=pc.u.ROOT/'sisters'


def samples(info):
    name=info['name']+1&65535
    end=info['events'][0x47c][1]&65535
    for bank in range(256):
        yield bank,name,end,0x490,1
    for delta in (-256,-2,-1,1,2,256):
        yield 0x4f,name+delta,end,0x492,1
        yield 0x4f,name,end+delta,0x490,1
    for last in (0x490,0x492):
        for depth in (0,1,2,15):
            yield 0x4f,name,end,last,depth


def record(root,cart,info):
    from unittest.mock import patch
    with patch.object(doors.cpu,'cases',samples):
        doors.cpu.probe(root/'name',cart,info)
    pc.run.probe(root/'primula',cart,fixture='primula.lua')


def verify(root,cart,info,*,extra=(),expanded=()):
    path=root/'name'
    check((path/'sha256.txt').read_text()==r.sha(cart),'Wrong name image')
    rows=list(samples(info))
    cases=[tuple(map(int,line.split()))for line in (path/'cases.txt').read_text().splitlines()]
    lines=(path/'paths.tsv').read_text().splitlines()
    check(cases==rows and len(lines)==len(rows),'Incomplete name tests')
    name=info['name']+1&65535
    end=info['events'][0x47c][1]&65535
    for (bank,cursor,limit,_,_),line in zip(rows,lines):
        hit=bank==0x53 or (bank,cursor,limit)==(0x4f,name,end)
        target=0x542206 if hit else 0xc01c8c
        check(line==f'{target:06X} {bank:02X} {cursor:04X} {limit:04X} B8','Unexpected name gate '+line)
    return dict(branches=len(rows),bank=pc.probes(root/'primula',r.sha(cart),[*info['marks'],*extra],expanded=expanded))


if __name__=='__main__':
    base=s.parent()
    info=s.event(base)
    cart=s.build(base)
    path=ROOT/r.sha(cart)[:8]
    record(path,cart,info)
    print(verify(path,cart,info))
