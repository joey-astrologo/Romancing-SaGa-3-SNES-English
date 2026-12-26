"""Loanne travel plans, the Pidona bartender and Yarmouth's trade route."""
from . import carnation as parent, larkspur_lance as lance, larkspur_cross as cross
from . import foxglove_pub as pub, hyacinth as town
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'delphinium'


def layers():
    cart=parent.read()
    return [lance.event(f.read()),cross.event(cart),pub.event(parent.parent.read()),town.event(cart)]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(f.read(),cart,parent.parent.read(),cart)):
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


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Delphinium')
    return cart


def story():
    from . import larkspur_lance_run as l,foxglove_pub_run as w,hyacinth_run as y,larkspur_cross_run as c
    cart=read()
    y.paired(FINAL/'yarmouth',build(0x624),cart)
    w.paired(FINAL/'pub',build(0x500),cart)
    l.record(FINAL/'lance',cart)
    c.record(FINAL/'cross',cart)


def safety():
    parent.parent.record_safety(FINAL,read())


def replay():
    parent.parent.record_controls(FINAL,read())


SHA='2988228b8a11c2ab26e56eff42a0525f9787887de41b68b85b8bd99eee0086f5'
IPS='322f36226163262709c119b011ec439f552f2164d389e51a11d5b0eb80d2d4c3'
FINAL=ROOT/SHA[:8]
