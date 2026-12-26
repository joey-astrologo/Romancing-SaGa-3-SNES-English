"""Sinon and the alternate Yarmouth battle draws on the verified Aster cartridge."""
from . import aster as a, aster_sinon as s, bluebell_battle as g
from .remaster import check

r,h=a.r,a.h
ROOT=r.WORK/'petunia'
BATTLE='d210112fa5482f504e1368036dcd16942682ab6586f03ad1a6e17daf40b11859'
SHA='c403c1cedcce64068d7c3e18f4ae4e987d46134f76f2ba3b48d654b7874ee2d4'
IPS='b742c8d69229911264e594b81086bc1768c27702672dc910ae4c6a55c8843ee7'
FINAL=ROOT/SHA[:8]


def fields():
    return [*a.fields(),s.event(a.read())]


def build():
    base=a.read()
    info=s.event(base)
    control=s.build(base)
    battle=g.apply(base)
    joined=g.apply(control)
    check((r.sha(control),r.sha(battle),r.sha(joined))==(s.SHA,BATTLE,SHA),'Changed Petunia')
    check(a.p.q.yew.join(battle,base,info['edits']+s.reader(base,info))==joined,'Changed layer order')
    return control,battle,joined


def pilot():
    images=build()
    FINAL.mkdir(parents=True)
    for tag,cart in zip(('control','battle-only','test'),images):
        (FINAL/(tag+'.sfc')).write_bytes(cart)
    h.j.fight.fight(FINAL/'outpost',cart)
    print(h.j.fight.verify(FINAL/'outpost',cart),flush=True)
    h.j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)
    print(h.j.s.v.prev.prev.routes.verify(FINAL/'routes',cart),flush=True)
    h.c.record_checks(FINAL,cart)


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Wrong Petunia image')
    return image


def battle():
    g.record(FINAL/'battle',(FINAL/'control.sfc').read_bytes(),read())


def readers():
    from . import aster_sinon_probe as gate, hibiscus_shadow_probe as doors
    cart=read()
    gate.fixture(FINAL/'sinon/before',a.read())
    gate.fixture(FINAL/'sinon/after',cart)
    continue_checks()


def continue_checks():
    from . import aster_sinon_probe as gate, hibiscus_shadow_probe as doors
    cart=read()
    print(gate.verify(FINAL/'sinon',SHA),flush=True)
    doors.record(FINAL/'guard',cart)
    a.primula_probe.record(FINAL,cart,a.s.event(a.s.parent()))
    h.j.s.v.repair.a.record(FINAL/'repair',cart)
    h.door.run.capture_all(FINAL/'shadow',cart)


def safety():
    import json
    old=h.j.s.v.prev.prev
    cart=read()
    data=fields()
    result=old.p.l.iris.check_matrix(FINAL,cart,SHA,data,kitchen=True)
    result['high_edges']=old.qc.run.k.check_edges(FINAL/'edges',cart)
    prior=json.loads((a.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=173,probes=604677)),
          'Changed Petunia compatibility matrix')
    h.c.verify_edges(FINAL,data)
    return result
