"""Faros pub, street and household scripts, plus palace-safe sword commands."""
# Resolve the shared Thomas reference first. The full parent chain otherwise
# exceeds the standard Python import depth when run via unittest.
from . import cumin
from . import moss as parent,foxglove_faros as town,campanula_palace as combat
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'purslane'


def layers():
    return [town.event(town.parent.read())]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    source=town.parent.read()
    edits=layers()[0]['edits']
    check(all(cart[a:a+len(d)]==source[a:a+len(d)]for a,d in edits),'Faros collision')
    if exclude==0x711:
        return combat.apply(cart)
    control=f.c.q.yew.join(cart,cart,edits)
    if exclude=='battle':
        return control
    trial=combat.apply(control)
    check(trial==f.c.q.yew.join(combat.apply(cart),cart,edits),'Sword collision')
    return trial


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Purslane')
    return cart


def story():
    from . import foxglove_faros_run as u
    from . import foxglove_faros_check as q
    area=FINAL/'faros'
    u.paired(area,build(0x711),read())
    (area/'index.html').write_text(q.gallery(area))


def battle():
    root=FINAL/'battle'
    before=build('battle')
    combat.u.record(root,before,read())
    combat.assisted(root,before,read())
    combat.publish(root,before,read())


def safety():
    parent.parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.parent.safeguards.record_controls(FINAL,read())


def storage():
    parent.pool.probe.run.probe(FINAL/'pool',read())



SHA='e87d14f2a46b9d6ad2942205536d3f6d484afd7f04a371816955bd6ba15cf181'
IPS='39514cb4d7c7420a57d9241edcf8b8ace3133323688dcc0cd9140e06bab492ed'
FINAL=ROOT/SHA[:8]
