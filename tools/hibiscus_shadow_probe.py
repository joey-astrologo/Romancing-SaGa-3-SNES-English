"""Check both doors and the earlier speakers through the installed 4F5C CPU chain."""
from unittest.mock import patch
from . import hibiscus_shadow as m,hibiscus_gates_probe as cpu
from .remaster import check


def samples():
    yield from cpu.cases(m.j.gate.event(m.j.s.read()))
    for pos,end,n,_,_,_,_ in m.event(m.j.read())['rows'].values():
        for bank in range(256):
            yield bank,pos,end,n,0
        for depth in range(1,256):
            yield 0xfb,pos,end,n,depth
        for delta in (-2,-1,1,2):
            yield 0xfb,pos+delta,end,n,0
            yield 0xfb,pos,end+delta,n,0
            yield 0xfb,pos,end,n+delta,0


def record(root,cart):
    # Reuse the exact disposable ROM and Lua driver. Supply only a longer input file.
    rows=list(samples())
    with patch.object(cpu,'cases',lambda _:iter(rows)):
        cpu.probe(root,cart,None)


def verify(root,cart):
    check((root/'sha256.txt').read_text().strip()==m.r.sha(cart),'Different CPU image')
    entries=[tuple(map(int,s.split()))for s in (root/'cases.txt').read_text().splitlines()]
    lines=(root/'paths.tsv').read_text().splitlines()
    check(entries==list(samples())and len(entries)==len(lines),'Missing CPU inputs')
    prior=m.j.gate.ROOT/'guard'
    cpu.verify(prior,m.j.gate.read(),m.j.gate.event(m.j.s.read()))
    old=(prior/'paths.tsv').read_text().splitlines()
    check(lines[:len(old)]==old,'Earlier speaker or government gate changed')
    rows=m.event(m.j.read())['rows']
    hits=[]
    for (b,pc,end,n,d),line in zip(entries[len(old):],lines[len(old):]):
        where,x=(0x542206 if b==0x53 else 0xc01c8c),0xb8
        if b==0xfb and d==0 and n in rows and rows[n][:2]==(pc,end):
            where,x,b,pc,end=0xc02095,0x56,0x4d,*rows[n][3:5]
            hits.append(n)
        check(line==f'{where:06X} {b:02X} {pc:04X} {end:04X} {x:02X}','Wrong CPU transfer '+line)
    check(hits==list(m.GATES),'Unexpected active gate count')
    return dict(total=len(lines),original=len(old),new=len(lines)-len(old),hits=hits)
