"""Check each isolated bank-75 insertion against all of its parent's markers."""
from . import cosmos as p
from .remaster import check
r=p.r


def probes(root,layer,parent,old_layers,digest,*,record=False):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    b=parent.read()
    info=layer.event(b)
    cart=layer.build(b)
    if record:
        root.mkdir(exist_ok=True,parents=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    marks=[m for part in old_layers()for m in part['marks']if m>>16==0x75]+info['marks']
    report=cc.probes(root/'bank',r.sha(cart),marks)
    for address,raw in p.edits(p.n.read(),marks):
        check(cart[address:address+len(raw)]==raw,'Changed Cosmos bitmap or hook')
    check(r.sha(cart)==digest and(root/'selector/sha256.txt').read_text()==digest,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(parent.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)
