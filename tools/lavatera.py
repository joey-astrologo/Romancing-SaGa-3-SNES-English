"""Join the Muse visitors, Taftan square and Dogrose over Nigella."""
from . import nigella as n, foxglove_follow as visit, taftan_square as square, dogrose
from .remaster import check

a,p,r=n.a,n.p,n.r
ROOT=r.WORK/'lavatera'


def layer(base):
    other=visit.event(base)
    town=square.event(base)
    check(r.sha(square.build(base))=='f0479ed0a7ccb25b2cc98797d7b15d39f8311bb1820ab6ba7a6c29d0aef24709',
          'Unrecognized Taftan scripts')
    gate=square.dispatch(base,town)
    fields=dict(edits=other['edits']+[e for e in town['edits']if e not in gate],
                marks=other['marks']+town['marks'],events={**other['events'],**town['events']})
    check(len(fields['marks'])==693 and len(fields['events'])==13,'Unexpected Lavatera scripts')
    a.p.validate_layer(base,fields)
    fields['edits']+=gate
    return fields


def build():
    b=n.read()
    data=layer(b)['edits']
    plain=a.p.q.yew.join(b,b,data)
    trial=a.p.q.yew.join(b,b,data+dogrose.edits(b))
    check(dogrose.apply(plain)==trial,'Unexpected battle overlay')
    return plain,trial


def fields():
    return [*n.fields(),layer(n.read())]


SHA='41ea470e477e4b4ebf5e3cd4c542b908dbd84c3a4769bed911575cb513ec1f05'
IPS='e9fb2e9fa0b24c277d25902e7ac49ade64d96711c40295166c1ee4b60215432f'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Lavatera')
    return cart


def story():
    from . import foxglove_follow_run as v, taftan_square_run as s, taftan_square_probe as probe
    cart=read()
    v.paired(FINAL/'visitors',n.read(),cart)
    s.record(FINAL/'town',cart)
    probe.extra(FINAL/'town',cart)


def battle():
    from . import dogrose_check as d
    before,trial=build()
    d.u.record(FINAL/'battle',before,trial)
    d.publish(FINAL/'battle',before,trial)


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
