"""Ryblov's streets and pub, with the five-cell sword commands."""
from . import daisy as parent, foxglove_ryblov as town, campanula_order as combat, alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'lily'


def layers():
    return [town.event(town.parent.read())]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    if exclude==0x6fb:
        return combat.apply(cart)
    source=town.parent.read()
    edits=layers()[0]['edits']
    for addr,data in edits:
        check(cart[addr:addr+len(data)]==source[addr:addr+len(data)],'Overlapping Ryblov data')
    before=f.c.q.yew.join(cart,cart,edits)
    if exclude=='battle':
        return before
    after=combat.apply(before)
    check(after==f.c.q.yew.join(combat.apply(cart),cart,edits),'Battle collision')
    return after


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Lily')
    return cart


def story():
    from . import foxglove_ryblov_run as m, foxglove_ryblov_check as q
    path=FINAL/'ryblov'
    m.paired(path,build(0x6fb),read())
    (path/'index.html').write_text(q.gallery(path))


def battle():
    from . import campanula_run as u, campanula_check as c
    root=FINAL/'battle'
    before=build('battle')
    u.record(root,before,read())
    u.assisted(root/'probes',before,read())
    print(c.publish(root,before,read()))


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='989e78ef1834d64185ea7b89873985546f2c94e70073684d2776f68b4b12869f'
IPS='9a79a7d2e4ccf0b0a52a67964c551406f8db5b2a0f0b9e416f9141fe225b9f50'
FINAL=ROOT/SHA[:8]
