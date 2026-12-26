"""Pidona assignments and the four additional labels in the rescue battles."""
from . import flax as f, foxglove_orders as o, daphne as d
from .remaster import check

ROOT=f.ROOT.parent/'calendula'
p,r=f.p,f.r


def build():
    interim=o.build(f.read())
    final=d.compact(interim)
    check(final==f.c.q.yew.join(d.compact(f.read()),f.read(),o.event(f.read())['edits']),'Overlapping changes')
    return interim,final


def fields():
    return [*f.fields(),o.event(f.read())]


SHA='beecfab80bb908c1246ed76fbdf70664e56566822a22ba1119e16037175cdf19'
IPS='af6a50a16d10f2050ae116047d62d07e0214b211e44c355c539a1450c22b67e3'
FINAL=ROOT/SHA[:8]


def read():
    data=(FINAL/'test.sfc').read_bytes()
    check(r.sha(data)==SHA,'Wrong Calendula')
    return data


def battle():
    interim,trial=build()
    check(trial==read(),'Unexpected trial')
    d.u.record(FINAL/'battle',interim,trial,*f.cold_inputs())


def orders():
    from . import foxglove_orders_run as v,taftan_square_probe as guards
    cart=read()
    v.paired(FINAL/'orders',d.compact(f.read()),cart)
    guards.extra(FINAL/'guards',cart)


def record():
    j=p.h.j
    t=read()
    j.fight.fight(FINAL/'outpost',t)
    print(j.fight.verify(FINAL/'outpost',t),flush=True)
    p.h.c.record_checks(FINAL,t)


def replay():
    from . import quince_run
    j=p.h.j
    cart=read()
    quince_run.probe(FINAL/"cosmos",cart,fixture="cosmos.lua")
    p.a.primula_probe.record(FINAL,cart,p.a.s.event(p.a.s.parent()))
    j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)
    j.s.v.repair.a.record(FINAL/'repair',cart)
    p.h.door.run.capture_all(FINAL/'shadow',cart)
