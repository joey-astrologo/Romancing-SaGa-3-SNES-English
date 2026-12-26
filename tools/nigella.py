"""Join the two independent translations on Anemone and replay the shared controls."""
from . import anemone as a, foxglove as g, orchid_staff as s
from .remaster import check

r,p=a.r,a.petunia
ROOT=r.WORK/'nigella'


def layer(base):
    parts=g.layer(base),s.event(base)
    result=dict(edits=[item for part in parts for item in part['edits']],
                marks=[m for part in parts for m in part['marks']],
                events={k:v for part in parts for k,v in part['events'].items()})
    check(len(result['marks'])==702 and len(result['events'])==12,'Changed Nigella scope')
    a.p.validate_layer(base,result)
    return result


def build():
    base=a.read()
    return a.p.q.yew.join(base,base,layer(base)['edits'])


def fields():
    return [*a.fields(),layer(a.read())]


SHA='d5c3071fa311d3a951a8bc72eaac2cc1a0e08eb3a35b474a9e37e38995e8284a'
IPS='e50bfee39c924d2fbee4eae076791302d21daf33ad04e43310c2b668450a9afb'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Nigella')
    return cart


def story():
    from . import foxglove_run, orchid_staff_run, gon_run
    cart=read()
    foxglove_run.paired(FINAL/'muse',a.read(),cart)
    orchid_staff_run.record(FINAL/'staff',cart)
    gon_run.record(FINAL,a.read(),cart)


def record():
    j=p.h.j
    t=read()
    j.fight.fight(FINAL/'outpost',t)
    print(j.fight.verify(FINAL/'outpost',t),flush=True)
    p.h.c.record_checks(FINAL,t)


def replay():
    j=p.h.j
    cart=read()
    p.a.primula_probe.record(FINAL,cart,p.a.s.event(p.a.s.parent()))
    j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)
    j.s.v.repair.a.record(FINAL/'repair',cart)
    p.h.door.run.capture_all(FINAL/'shadow',cart)
