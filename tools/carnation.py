"""Thomas and Sarah, Pidona's street junction and two spoken attacks."""
from . import alyssum as parent, larkspur_table as table, foxglove_streets as street, haworthia as speech
from .remaster import check

f,r=parent.f,parent.r
ROOT=r.WORK/'carnation'


def layers():
    return [table.event(f.read()),street.event(parent.read())]


def fields():
    return [*parent.fields(),*layers()]


def build():
    cart=parent.read()
    (first,second)=layers()
    for addr,raw in first['edits']:
        check(cart[addr:addr+len(raw)]==f.read()[addr:addr+len(raw)],'Occupied 484 slot')
    overlay=sorted(first['edits']+second['edits'])
    check(all(a+len(d)<=end for (a,d),(end,_)in zip(overlay,overlay[1:])),'Overlapping field edits')
    interim=f.c.q.yew.join(cart,cart,overlay)
    final=speech.apply(interim)
    check(final==f.c.q.yew.join(speech.apply(cart),cart,overlay),'Speech collision')
    return interim,final


SHA='4acd8f5fea01e961a39a1065e75448098dfcc53181772efd6a14f16f6bc0164a'
IPS='0de9591adecc6a8783f2789817fbfd6e9171249b274cb8db63ee0ad3a7c7f2df'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Carnation')
    return cart


def battle():
    from . import haworthia_run as v
    before,trial=build()
    check(trial==read(),'Different candidate')
    v.record(FINAL/'battle',before,trial,*f.cold_inputs())


def control():
    return f.c.q.yew.join(speech.apply(parent.read()),parent.read(),table.event(f.read())['edits'])


def story():
    from . import larkspur_table_run as v,foxglove_streets_run as t
    t.paired(FINAL/'streets',control(),read())
    v.record(FINAL/'table',read())


def safety():
    parent.record_safety(FINAL,read())


def replay():
    parent.record_controls(FINAL,read())
