"""Guard probes on the private name study and the earlier court, shadow and Sarah paths."""
from unittest.mock import patch
from . import taftan_square as s,primula_probe as probe,quince_run,lotan_check
from .remaster import check

r,n,old=s.r,s.n,probe.doors
EARLIER=r.WORK/'hibiscus/shadow/final/guard'


def cases(info):
    for num,cursor,_ in info['calls']:
        pc,end=cursor&65535,info['events'][num][1]&65535
        for bank in range(256):
            yield bank,pc,end,num,0
        for offset in (-256,-2,-1,1,2,256):
            yield 0x4f,pc+offset,end,num,1
            yield 0x4f,pc,end+offset,num,1
            yield 0x4f,pc,end,num+offset,1
        for depth in (1,2,15,255):
            yield 0x4f,pc,end,num,depth


def capture(root,cart):
    info=s.event(n.read())
    initial=probe.s.event(probe.s.parent())
    probe.record(root,cart,initial)
    quince_run.k.directory_trial.sweep(root,cart,[],direct=True)
    extra(root,cart,info)


def extra(root,cart,info=None):
    if info is None:
        info=s.event(n.read())
    old.record(root/'earlier',cart)
    with patch.object(old.cpu,'cases',cases):
        old.cpu.probe(root/'names',cart,info)


def proof(root,cart):
    info=s.event(n.read())
    initial=probe.s.event(probe.s.parent())
    base_marker=n.read()[s.p.TABLE:s.p.TABLE+s.p.SIZE]
    marks=[i for i in range(s.p.FIRST,s.p.STOP)
           if base_marker[(i-s.p.FIRST)//8]&1<<(i%8)]
    extra=sorted(set(marks)-set(initial['marks']))+info['marks']
    check(dict(s.p.edits(s.p.j.read(),initial['marks']+extra))[s.p.TABLE]==cart[s.p.TABLE:s.p.TABLE+s.p.SIZE],
          'Changed Primula markers')
    cpu=probe.verify(root,cart,initial,extra=extra)
    additions=verify_extra(root,cart,info)
    prior=n.FINAL/'safety/routing/selector'
    reference=(prior/'lookups.tsv').read_text().splitlines()
    for num,(lo,hi)in info['events'].items():
        reference[num]=f'{num:03X}\t4F\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check((root/'selector/sha256.txt').read_text().strip()==r.sha(cart)and
          (root/'selector/lookups.tsv').read_text().splitlines()==reference,'Wrong selectors')
    lotan_check.selector(reference)
    return dict(**cpu,**additions,selectors=len(reference),
                added=len(info['marks']),total=len(marks)+len(info['marks']))


def verify_extra(root,cart,info=None):
    if info is None:
        info=s.event(n.read())
    for address,data in info['edits']:
        check(cart[address:address+len(data)]==data,'Changed square overlay')
    old.verify(root/'earlier',cart)
    first=root/'earlier/paths.tsv'
    check(first.read_bytes()==(EARLIER/'paths.tsv').read_bytes(),'Earlier fallback changed')
    folder=root/'names'
    entries=[tuple(map(int,v.split()))for v in (folder/'cases.txt').read_text().splitlines()]
    traces=(folder/'paths.tsv').read_text().splitlines()
    check((folder/'sha256.txt').read_text()==r.sha(cart)and entries==list(cases(info))and len(entries)==len(traces),
          'Incomplete speaker probes')
    accepted={(0x4f,pc&65535,info['events'][num][1]&65535,num)for num,pc,_ in info['calls']}
    hits=0
    for (b,pc,end,num,depth),line in zip(entries,traces):
        active=(b,pc,end,num)in accepted
        target=0x542206 if b==0x53 or active else 0xc01c8c
        check(line==f'{target:06X} {b:02X} {pc:04X} {end:04X} B8','Wrong guard path '+line)
        hits+=active
    check(hits==45,'Wrong hit count')
    return dict(guard=len(entries),hits=hits,prior=len(first.read_text().splitlines()))
