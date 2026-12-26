"""Warnings and landings on both wedding voyage routes."""
from . import cumin
from . import pomelo as parent,larkspur_shipwreck as shore,larkspur_warning as stairs
from . import acacia_pool as pool,alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'chamomile'


def layers():
    return [m.event(m.parent())for m in (shore,stairs)]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    changes=[]
    for part,module in zip(layers(),(shore,stairs)):
        if exclude in part['events']:
            continue
        source=module.parent()
        for pc,data in part['edits']:
            check(cart[pc:pc+len(data)]==source[pc:pc+len(data)],'Changed location '+hex(pc))
            changes.append((pc,data))
    return f.c.q.yew.join(cart,cart,changes)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Chamomile')
    return cart


def story():
    from . import larkspur_shipwreck_run as u
    u.record(FINAL/'shore',read())


def escort():
    from . import larkspur_warning_run as u
    u.record(FINAL/'stairs',read())
    u.edited(FINAL/'edited',read())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    pool.probe.run.probe(FINAL/'pool',read())


SHA='dd28897e4d20d2687267b93ab532cc4d3ad7496b6565e1ab677321353cb64a77'
IPS='2a0fa44cca7503d8e530a0e558ad285d082ea96d4d2c6cb7d8cd48c886a43b94'
FINAL=ROOT/SHA[:8]
