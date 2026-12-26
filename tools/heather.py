"""Keep Loanne's two active doors separate from the Bluebell combat trial."""
from . import bluebell as trial, hibiscus_shadow_check as study
from .remaster import check
from concurrent.futures import ThreadPoolExecutor

r,c,j,door=trial.r,trial.c,trial.j,trial.door
ROOT=r.WORK/'heather'
SHA=trial.CONTROL
IPS='7ae1e0401b85e29c59b17e4b8442af8f9762600c491b0a4b13504cce73a3877d'
FINAL=ROOT/SHA[:8]
fields=trial.fields


def build():
    prior=j.read()
    join=j.s.v.prev.yew.join
    body=join(c.read(),prior,door.event(prior)['edits'])
    check(r.sha(body)==SHA and body==join(door.build(prior),prior,c.w.g.event(prior)['edits']),
          'Different bedroom composition')
    return body


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Changed Heather')
    return image


def pilot():
    image=build()
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        fight=pool.submit(j.fight.fight,FINAL/'outpost',image)
        check_old=pool.submit(j.s.v.prev.prev.routes.capture,FINAL/'routes',image)
        fight.result()
        print(j.fight.verify(FINAL/'outpost',image),flush=True)
        check_old.result()
        print(j.s.v.prev.prev.routes.verify(FINAL/'routes',image),flush=True)


def rooms():
    image=read()
    door.run.capture_all(FINAL/'shadow',image)
    study.cpu.record(FINAL/'shadow/guard',image)
    j.gate.capture(FINAL/'government',image,previous=None,purchases=False)
    j.s.v.repair.a.record(FINAL/'repair',image)


def record():
    image=read()
    j.s.v.prev.prev.routes.verify(FINAL/'routes',image)
    c.record_checks(FINAL,image)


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
