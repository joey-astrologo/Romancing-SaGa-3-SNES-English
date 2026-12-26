"""Guard's explanations at Zweig and two sword commands in Julian's opening."""
from . import geranium as parent, zweig_gate as gate, campanula as combat,alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'tulip'


def layers():
    return [gate.event(gate.parent.read())]


def fields():
    return [*parent.fields(),*layers()]


def build(exclude=None):
    cart=parent.read()
    group=layers()[0]
    check(set(group['events'])=={0x5cf,0x5d2},'Registration is still a separate trial')
    edits=group['edits']if exclude not in group['events']else []
    for a,d in edits:
        check(cart[a:a+len(d)]==gate.parent.read()[a:a+len(d)],'Occupied Zweig slot')
    before=f.c.q.yew.join(cart,cart,edits)
    after=combat.apply(before)
    check(after==f.c.q.yew.join(combat.apply(cart),cart,edits),'Battle collision')
    return after


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Tulip image')
    return cart


def story():
    from . import zweig_gate_run as z
    z.paired(FINAL/'gate',build(0x5cf),read())


def battle_base():
    cart=parent.read()
    before=f.c.q.yew.join(cart,cart,layers()[0]['edits'])
    check(combat.apply(before)==read(),'Wrong battle overlays')
    return before


def battle():
    from . import campanula_run as u
    base=battle_base()
    u.record(FINAL/'battle',base,read())
    u.assisted(FINAL/'battle/probes',base,read())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='33447807e5d9f21ba61873d3c0314ab2b5de9a186bf90308b965a44f161940b1'
IPS='bc29f77a70821b9d251db69765581fed14949c30112f13b5a01754b1954dc287'
FINAL=ROOT/SHA[:8]
