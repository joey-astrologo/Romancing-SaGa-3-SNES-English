"""The forest and cave, Muse's dream and invitation, and five battle graphics."""
from . import periwinkle as parent, larkspur_forest as forest, foxglove_muse as muse, brunnera as combat
from . import alyssum as safeguards
from .remaster import check

f,r=parent.f,parent.r
ROOT=r.WORK/'dianthus'


def layers():
    return [forest.event(forest.parent()),muse.event(muse.d.read())]


def fields():
    return [*parent.fields(),*layers()]


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(forest.parent(),muse.d.read())):
        if exclude in part['events']:
            continue
        for addr,raw in part['edits']:
            check(cart[addr:addr+len(raw)]==source[addr:addr+len(raw)],'Parent collision')
            edits.append((addr,raw))
    changes=sorted(edits)
    check(all(a+len(d)<=end for (a,d),(end,_)in zip(changes,changes[1:])),'Overlapping field edits')
    intermediate=f.c.q.yew.join(cart,cart,changes)
    result=combat.apply(intermediate)
    check(result==f.c.q.yew.join(combat.apply(cart),cart,changes),'Combat overlay collision')
    return intermediate,result


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Dianthus')
    return cart


def story():
    from . import foxglove_muse_run as m, larkspur_forest_run as w
    m.paired(FINAL/'muse',build(0x569)[-1],read())
    w.record(FINAL/'forest-complete',read())


def battle():
    from . import brunnera_run as u
    before,after=build()
    check(after==read(),'Changed combined trial')
    u.record(FINAL/'battle',before,after,*f.cold_inputs())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())


SHA='7e842e8f8606174c76faf6c104c8446b4b73176702acfa4be29897549636531d'
IPS='a962da74dcf3230ad50fe0e1f3c0f3ca01cf770037a2b32204c2e99949fbc782'
FINAL=ROOT/SHA[:8]
