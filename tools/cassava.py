"""Wilmington and Julian’s escort assignment on Cardoon."""
from . import cumin
from . import cardoon as parent,foxglove_wilmington as town,larkspur_guardian as ship
from . import acacia_pool as pool,alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'cassava'


def layers():
    return [module.event(module.parent.read())for module in (town,ship)]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    changes=[]
    for part,module in zip(layers(),(town,ship)):
        if exclude in part['events']:
            continue
        source=module.parent.read()
        for pc,data in part['edits']:
            check(cart[pc:pc+len(data)]==source[pc:pc+len(data)],'Occupied location '+hex(pc))
            changes.append((pc,data))
    changes.sort()
    check(all(a+len(d)<=b for (a,d),(b,_)in zip(changes,changes[1:])),'Overlapping layers')
    return f.c.q.yew.join(cart,cart,changes)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Cassava')
    return cart


def story():
    from . import foxglove_wilmington_run as u
    u.paired(FINAL/'town',build(0x725),read())


def escort():
    from . import larkspur_guardian_run as v
    v.record(FINAL/'ship',read())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    pool.probe.run.probe(FINAL/'pool',read())


SHA='c5e6b0418d84b10b8b279a58d0b854339017d91dffb38a71307f828395f4fef6'
IPS='ba709ddde9d529f3d2e280f577202198b59eb3eaaf0f2516708684e88924dcfc'
FINAL=ROOT/SHA[:8]
