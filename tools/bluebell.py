"""Loanne bedroom plus Yarmouth attack announcements and targets."""
from . import crocus as c, hibiscus_shadow as door, jonquil_battle as battle
from .remaster import check

j,r=c.j,c.r
ROOT=r.WORK/'bluebell'


def fields():
    return [*c.fields(),door.event(j.read())]


def build():
    base=j.read()
    prior=c.read()
    info=door.event(base)
    join=j.s.v.prev.yew.join
    check(r.sha(join(base,base,info['edits']))==door.SHA and
          r.sha(battle.apply(base))==battle.SHA,'Wrong bedroom or Yarmouth base')
    control=join(prior,base,info['edits'])
    combat=battle.apply(prior)
    trial=battle.apply(control)
    check(trial==join(combat,base,info['edits']),'Order-dependent overlay')
    check(trial==join(battle.apply(door.build(base)),base,c.w.g.event(base)['edits']),
          'Changed bedside branch')
    return control,combat,trial


CONTROL='01cee5132371be15e54de474c7be519442789c5cc2f095b3b170b0fc01561150'
COMBAT='9d7a5b0fb130aa6b10e429c06b8b3359ae1a67988e42b96da9e7667f94ab72cc'
SHA='046863d925f29492807ae85dd843ad1e3540934f744743414886e1161b5a5b40'
IPS='b5f5237f6a586ca02da34cb6d85ad5770c84af08a51be6aff0ea3e804c6b413a'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Changed Bluebell cartridge')
    return cart


def pilot():
    parts=build()
    check(tuple(map(r.sha,parts))==(CONTROL,COMBAT,SHA),'Changed Bluebell')
    FINAL.mkdir(parents=True)
    for label,image in zip(('control','combat','test'),parts):
        (FINAL/(label+'.sfc')).write_bytes(image)
    j.fight.fight(FINAL/'outpost',image)
    print(j.fight.verify(FINAL/'outpost',image),flush=True)
    battle.record(FINAL/'battle',parts[0],image)


def rooms():
    cart=read()
    from . import hibiscus_shadow_probe as gates
    door.run.capture_all(FINAL/'shadow',cart)
    gates.record(FINAL/'shadow/guard',cart)
    j.gate.capture(FINAL/'government',cart,previous=None,purchases=False)


def replay():
    cart=read()
    j.s.v.repair.a.record(FINAL/'repair',cart)
    j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)


def safety():
    import json
    old=j.s.v.prev.prev
    cart=read()
    data=fields()
    result=old.p.l.iris.check_matrix(FINAL,cart,SHA,data,kitchen=True)
    result['high_edges']=old.qc.run.k.check_edges(FINAL/'edges',cart)
    prior=json.loads((c.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=170)),
          'Changed compatibility matrix')
    c.verify_edges(FINAL,data)
    return result
