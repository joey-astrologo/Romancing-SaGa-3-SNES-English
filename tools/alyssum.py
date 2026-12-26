"""Business proposal, Loanne pub and Yarmouth residents on top of Calendula."""
from . import calendula as parent, larkspur_pub as pub, foxglove_firm as firm, lupine as town
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'alyssum'


def layers():
    old=f.read()
    return [pub.event(old),firm.event(old),town.event(parent.read())]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(f.read(),f.read(),cart)):
        if exclude in part['events']:
            continue
        for addr,raw in part['edits']:
            check(cart[addr:addr+len(raw)]==source[addr:addr+len(raw)],'Parent collision')
            edits.append((addr,raw))
    changes=sorted(edits)
    check(all(a+len(d)<=end for (a,d),(end,_)in zip(changes,changes[1:])),'Overlapping field edits')
    return f.c.q.yew.join(cart,cart,changes)


def fields():
    return [*parent.fields(),*layers()]


SHA='c750043a751d74630319a7239265e7a956a1c3569420e19a01fa9f61db90bc29'
IPS='203a012800a7c59c8636b37d454d0b5894f485f0ee61ab73cc1fb5c3a96a6fbd'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Alyssum')
    return cart


def story():
    from . import larkspur_pub_run as l,foxglove_firm_run as w,lupine_run as y
    cart=read()
    y.paired(FINAL/'seahawk',build(0x61f),cart)
    w.paired(FINAL/'firm',build(0x542),cart)
    l.record(FINAL/'loanne',cart)


def safety():
    record_safety(FINAL,read())


def record_safety(folder,cart):
    from . import taftan_square_probe as guards
    j=f.p.h.j
    j.fight.fight(folder/'outpost',cart)
    f.p.h.c.record_checks(folder,cart)
    guards.extra(folder/'guards',cart)


def replay():
    record_controls(FINAL,read())


def record_controls(folder,cart):
    from . import quince_run
    j=f.p.h.j
    quince_run.probe(folder/"cosmos",cart,fixture="cosmos.lua")
    f.p.a.primula_probe.record(folder,cart,f.p.a.s.event(f.p.a.s.parent()))
    j.s.v.prev.prev.routes.capture(folder/'routes',cart,2)
    j.s.v.repair.a.record(folder/'repair',cart)
    f.p.h.door.run.capture_all(folder/'shadow',cart)
