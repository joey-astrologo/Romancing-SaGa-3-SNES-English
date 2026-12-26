"""The bard in Godwin's cave and chests in Muse's dream."""
from . import fuchsia as parent,larkspur_cave as cave,foxglove_chest as chest,alyssum as safeguards
from .remaster import check

f,r=parent.f,parent.r
ROOT=r.WORK/'geranium'


def layers():
    return [cave.event(cave.parent()),chest.event(chest.m.d.read())]


def fields():
    return [*parent.fields(),*layers()]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(cave.parent(),chest.m.d.read())):
        if exclude in part['events']:
            continue
        for addr,raw in part['edits']:
            check(cart[addr:addr+len(raw)]==source[addr:addr+len(raw)],'Overlapping parent')
            edits.append((addr,raw))
    edits.sort()
    check(all(a+len(d)<=stop for (a,d),(stop,_)in zip(edits,edits[1:])),'Overlapping scripts')
    return f.c.q.yew.join(cart,cart,edits)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Geranium')
    return cart


def story():
    from . import larkspur_cave_run as m,foxglove_chest_run as d
    m.record(FINAL/'cave',read())
    d.paired(FINAL/'chest',build(0x56c),read())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='c95ce86d631e410b9e429c4b5210ccdad26701e1d11dfa536c3b257e51439b20'
IPS='b8f64cc8275987cf1a4d5e9f07730a3fae211ce9a5323cd6a99e2b90aa3ae007'
FINAL=ROOT/SHA[:8]
