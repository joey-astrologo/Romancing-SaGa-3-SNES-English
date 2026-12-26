"""The guard in Zweig, rescuing Monika and confronting Godwin."""
from . import geranium as parent, zweig_gate as gate, larkspur_rescue as rescue, alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'violet'


def sources():
    return (gate.parent.read(),parent.read())


def layers():
    return [mod.event(cart)for mod,cart in zip((gate,rescue),sources())]


def fields():
    return [*parent.fields(),*layers()]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),sources()):
        if exclude in part['events']:
            continue
        for addr,raw in part['edits']:
            check(cart[addr:addr+len(raw)]==source[addr:addr+len(raw)],'Parent collision')
            edits.append((addr,raw))
    edits.sort()
    check(all(a+len(d)<=stop for (a,d),(stop,_)in zip(edits,edits[1:])),'Overlapping scripts')
    return f.c.q.yew.join(cart,cart,edits)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Violet')
    return cart


def story():
    from . import zweig_gate_run as a, larkspur_rescue_run as b
    a.paired(FINAL/'gate',build(0x5cf),read())
    b.record(FINAL/'rescue',read())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='f6df97cf83fb72ffe65f376b356b43066221093777a22567c0101ed64ec5466a'
IPS='ef18c58a1f446ace7ad76a2add86dc5ee9f9ea93faa4deba3249ff550c52f812'
FINAL=ROOT/SHA[:8]
