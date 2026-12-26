"""Pidona and Lightspeed, keeping the stock crisis calls in government."""
from . import marigold as m, pidona_dream as dream
from .remaster import check

v,r=m.v,m.r
ROOT=r.WORK/'sundew'
DREAM='4e9d65c1102ab36b5e11baf7633c1f9b33409d4e689030405d958f7653a204ab'


def fields():
    return [*v.fields(),m.story.event(v.read()),dream.event(m.read())]


def build():
    base=v.read()
    join=v.prev.yew.join
    sx=m.story.event(base)['edits']
    dx=dream.event(m.read())['edits']
    raw=join(base,base,sx)
    check(r.sha(raw)==m.sr.SHA and r.sha(join(m.read(),m.read(),dx))==DREAM,'Changed field overlay')
    check(r.sha(m.speed.apply(base))==m.speed.SHA,'Changed title')
    text=join(raw,m.read(),dx)
    control=m.speed.apply(raw)
    without=m.speed.apply(join(base,m.read(),dx))
    final=m.speed.apply(text)
    check(final==join(control,m.read(),dx)==join(without,base,sx),'Order-dependent overlay')
    return without,control,text,final


WITHOUT='03399a03010b2f6e27e6e95b8300e64fd255c9bdce8995ef40d6b6ac85706b5e'
CONTROL='af4d0ffb176ee77612b135d19f24f52ebba63c062cff8c82b93db27b27a740ae'
TEXT='c72a3eb516fe7a66cd1fdb9518377f1b1a0d44b0f74c36b33105ea722e282c3b'
SHA='3c8607d7936cd9250c2f5c5170cf3d3dae67f9804c562728042f74cb053db608'
IPS='381dc034014360758fdc505863e227b5e24eb82f57434b76163f657e76725c09'
FINAL=ROOT/SHA[:8]


def pilot():
    images=build()
    check(tuple(map(r.sha,images))==(WITHOUT,CONTROL,TEXT,SHA),'Wrong Sundew controls')
    FINAL.mkdir(parents=True)
    for name,b in zip(('without','control','text','test'),images):
        (FINAL/(name+'.sfc')).write_bytes(b)


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Changed Sundew image')
    return image


def battle():
    from . import verbena_speed_run as run,verbena_speed_check as proof
    control=(FINAL/'text.sfc').read_bytes()
    check(r.sha(control)==TEXT,'Wrong title control')
    run.record(FINAL/'speed',control,read())
    proof.verify(FINAL/'speed',control,read(),export=True)


def replay():
    b=read()
    v.repair.a.record(FINAL/'repair',b)
    v.prev.prev.routes.capture(FINAL/'routes',b,2)


def menus():
    from . import hibiscus_advisors_join as menu, hibiscus_policy_join as policy, hibiscus_military_check as army
    b=read()
    menu.record(FINAL,b)
    army.capture(FINAL/'military',b)
    policy.capture(FINAL/'policy',b)
    v.dev.capture(FINAL/'development',b)


def record():
    from . import sycamore,kalmia_probes
    from concurrent.futures import ThreadPoolExecutor
    b=read()
    check(build()[-1]==b,"Unexpected Sundew image")
    with ThreadPoolExecutor(2)as pool:
        job=pool.submit(sycamore.save_matrix,FINAL,b)
        v.prev.prev.qc.run.probe(FINAL/'bank',b)
        kalmia_probes.edges(FINAL/'edges',b)
        job.result()


def safety():
    import json
    b=read()
    result=v.prev.prev.p.l.iris.check_matrix(FINAL,b,SHA,fields(),kitchen=True)
    result['high_edges']=v.prev.prev.qc.run.k.check_edges(FINAL/'edges',b)
    prior=json.loads((v.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=164)),
          'Changed compatibility matrix')
    check((FINAL/'edges/routes.bin').read_bytes()==(v.FINAL/'edges/routes.bin').read_bytes(),
          'Changed bank 55 edge')
    check((FINAL/'bank/routes.bin').read_bytes()==(FINAL/'repair/probe/routes.bin').read_bytes(),
          'Disagreement between bank 4D sweeps')
    return result


