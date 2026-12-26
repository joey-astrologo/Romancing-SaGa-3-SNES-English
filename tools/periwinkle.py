"""Delphinium plus return ferries, shared news and Monika’s quarters."""
from . import delphinium as parent, verbascum as ports, foxglove_rumor as news, larkspur_quarters as rooms
from .remaster import check

f,r=parent.f,parent.r
ROOT=r.WORK/'periwinkle'


def layers():
    cart=parent.read()
    return [ports.event(cart),news.event(news.parent()),rooms.event(cart)]


def fields():
    return [*parent.fields(),*layers()]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(cart,news.parent(),cart)):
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
    check(r.sha(cart)==SHA,'Wrong Periwinkle')
    return cart


def story():
    from . import verbascum_run as v,foxglove_rumor_run as x,larkspur_quarters_run as q
    v.paired(FINAL/'ports',build(0x62b),read())
    x.paired(FINAL/'news',build(0x8b8),read())
    q.record(FINAL/'palace',read())


def safety():
    parent.parent.parent.record_safety(FINAL,read())


def replay():
    parent.parent.parent.record_controls(FINAL,read())


SHA='6b0e76f3f3db93c4874ce1e99a50b559b997646ffa8740b0bfa389f8cd3874bc'
IPS='9815c676db6f7286b7d94934458e424857b23ea18f5e86c0182cb7eeba3d1af9'
FINAL=ROOT/SHA[:8]
