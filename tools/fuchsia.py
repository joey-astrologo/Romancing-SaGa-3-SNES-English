"""Zweig streets and pub, the Pidona door and Monika's forest route."""
from . import dianthus as parent, zweig_streets as town, foxglove_door as door, larkspur_monika as monika
from .remaster import check

f,r=parent.f,parent.r
ROOT=r.WORK/'fuchsia'


def layers():
    cart=parent.read()
    return [town.event(cart),door.event(door.m.d.read()),monika.event(cart)]


def fields():
    return [*parent.fields(),*layers()]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(cart,door.m.d.read(),cart)):
        if exclude in part['events']:
            continue
        for addr,raw in part['edits']:
            check(cart[addr:addr+len(raw)]==source[addr:addr+len(raw)],'Parent collision')
            edits.append((addr,raw))
    changes=sorted(edits)
    check(all(a+len(d)<=end for (a,d),(end,_)in zip(changes,changes[1:])),'Overlapping field edits')
    return f.c.q.yew.join(cart,cart,changes)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Fuchsia')
    return cart


def story():
    from . import zweig_streets_run as z,foxglove_door_run as d,larkspur_monika_run as m
    z.paired(FINAL/'streets',build(0x5a1),read())
    m.record(FINAL/'monika',read())
    d.paired(FINAL/'door',build(0x54c),read())


def safety():
    parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.safeguards.record_controls(FINAL,read())


SHA='973a20305f2db9c6b53155b566964ee8486ff6e70589c7793a323fb000a0e491'
IPS='a116d720b216d1d2bb1e702b1b450563aeb722ecf4d8a2dc6334a9c55e28976b'
FINAL=ROOT/SHA[:8]
