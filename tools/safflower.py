"""Controller trial for Sarah’s recruitment decision in the additional field bank."""
from . import bluebell as b, crocus_sisters_run as route, primula as p, primula_names, primula_probe
from .remaster import check

s,r=route.g,p.r
ROOT=r.WORK/'safflower'
READER='d833d71e82a04e4e405682b38de4d09fc3b30b1f7a51341ec5fc53ad700ad5a9'
SHA='d9a89e9c9c6f370ce089695a6edff80aa94597a3931acaffb0a00aa7927974db'
FINAL=ROOT/SHA[:8]
PILOT=p.ROOT/'pilot'/SHA[:8]


def fields():
    return [*b.fields(),s.event(s.parent())]


def build():
    source=s.parent()
    info=s.event(source)
    check(r.sha(s.build(source))==route.SHA,'Different independent trial')
    base=p.install(b.read())
    check(r.sha(base)==READER,'Changed blank reader')
    p.validate_layer(base,info)
    body=p.q.yew.join(base,source,info['edits'])
    image=primula_names.install(body,info['name'],info['events'][0x47c][1])
    check(r.sha(image)==SHA and image==(PILOT/'test.sfc').read_bytes(),'Unexpected Safflower image')
    return image


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Wrong Safflower image')
    return image


def pilot():
    from concurrent.futures import ThreadPoolExecutor
    image=build()
    print(primula_probe.verify(PILOT,image,s.event(s.parent())),flush=True)
    print(b.j.fight.verify(PILOT/'outpost',image),flush=True)
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(route.cold,FINAL/'sisters',cart,trial)
              for cart,trial in ((image,True),(b.read(),False))]
        for job in jobs:
            job.result()
