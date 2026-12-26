"""Reintegrate the two held features without changing dormant throne calls."""
from . import sundew as s,hibiscus_gates as gate,sundew_robin as speech,marigold_council as fight
from .remaster import check

r=s.r
ROOT=r.WORK/'jonquil'


def fields():
    return [*s.fields(),gate.event(s.read())]


def build():
    base=s.read()
    ex=gate.event(base)['edits']
    join=s.v.prev.yew.join
    government=join(base,base,ex)
    robin=speech.apply(base)
    check(r.sha(government)==gate.SHA and r.sha(robin)==speech.SHA,'Different components')
    both=join(robin,base,ex)
    check(both==speech.apply(government),'Different edit order')
    return government,robin,both


SHA='9853717c9d95d653ca85a65142bf2e5c5d9223257cdebb2430dd2fdebde5e23c'
IPS='c593adf6dcd3680a71eb089fa91727093989441a6e58c7fd22397de12ba45a58'
FINAL=ROOT/SHA[:8]


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Changed Jonquil')
    return image


def pilot():
    from concurrent.futures import ThreadPoolExecutor
    gov,robin,cart=build()
    check(r.sha(cart)==SHA,'Changed pilot')
    FINAL.mkdir(parents=True)
    for name,image in [('government',gov),('robin',robin),('test',cart)]:
        (FINAL/(name+'.sfc')).write_bytes(image)
    fight.fight(FINAL/'outpost',cart)
    print(fight.verify(FINAL/'outpost',cart),flush=True)
    previous=FINAL/'parent'/'routes'/'narcissus'
    previous.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        a=pool.submit(speech.record,FINAL/'speech',gov,cart)
        n=speech.m.n
        for key in n.CASES:
            n.capture(previous/key,gov,key,45)
        speech.positions(FINAL/'phases',gov,cart)
        a.result()


def replay():
    b=read()
    s.v.repair.a.record(FINAL/'repair',b)
    s.v.prev.prev.routes.capture(FINAL/'routes',b,2)


def menus():
    from . import hibiscus_advisors_join as menu, hibiscus_policy_join as policy, hibiscus_military_check as army
    b=read()
    menu.record(FINAL,b)
    army.capture(FINAL/'military',b)
    policy.capture(FINAL/'policy',b)
    s.v.dev.capture(FINAL/'development',b)


def record():
    from . import sycamore,kalmia_probes
    from concurrent.futures import ThreadPoolExecutor
    b=read()
    check(build()[-1]==b,"Unexpected Jonquil image")
    with ThreadPoolExecutor(2)as pool:
        job=pool.submit(sycamore.save_matrix,FINAL,b)
        s.v.prev.prev.qc.run.probe(FINAL/'bank',b)
        kalmia_probes.edges(FINAL/'edges',b)
        job.result()


def safety():
    import json
    b=read()
    result=s.v.prev.prev.p.l.iris.check_matrix(FINAL,b,SHA,fields(),kitchen=True)
    result['high_edges']=s.v.prev.prev.qc.run.k.check_edges(FINAL/'edges',b)
    prior=json.loads((s.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=165)),
          'Changed compatibility matrix')
    check((FINAL/'edges/routes.bin').read_bytes()==(s.FINAL/'edges/routes.bin').read_bytes(),
          'Changed bank 55 edge')
    check((FINAL/'bank/routes.bin').read_bytes()==(FINAL/'repair/probe/routes.bin').read_bytes(),
          'Disagreement between bank 4D sweeps')
    return result


