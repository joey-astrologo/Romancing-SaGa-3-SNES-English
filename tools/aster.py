"""Sarah's tavern recruitment routes on the isolated Loanne bedroom cartridge."""
from . import heather as h, crocus_sisters_run as route, primula as p, primula_names, primula_probe
from .remaster import check

s,r=route.g,p.r
ROOT=r.WORK/'aster'
READER='32b2b0ef91af6298d2d1a364631573eb26378c14e51cae23c1ddfa6fb4f484e8'
SHA='c4c7c3e195bbf0825e0d1504123fc8d2c83c108f06a73b6344f8933a27f50cc9'
IPS='d252f0229e33fa860e5f8cb69e182e92e377cd15f1386c7d790cf61f72281481'
FINAL=ROOT/SHA[:8]


def fields():
    return [*h.fields(),s.event(s.parent())]


def build():
    source=s.parent()
    info=s.event(source)
    check(r.sha(s.build(source))==route.SHA,'Different independent Sarah trial')
    base=p.install(h.read())
    check(r.sha(base)==READER,'Unexpected blank reader')
    p.validate_layer(base,info)
    body=p.q.yew.join(base,source,info['edits'])
    image=primula_names.install(body,info['name'],info['events'][0x47c][1])
    check(r.sha(image)==SHA,'Wrong Aster trial')
    return image


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Wrong Aster image')
    return image


def pilot():
    image=build()
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(image)
    route.paired(FINAL/'sisters',h.read(),image)


def walk():
    root=FINAL/'sisters/walk'
    paths=[root/side for side in ('base','trial')]
    for path,sha in zip(paths,[h.SHA,SHA]):
        check((path/'sha256.txt').read_text()==sha and
              path.with_suffix('.keys').read_bytes()==route.approach()+route.s.moves('w50'),
              'Wrong Sarah approach')
    before,after=[(path/'field.tsv').read_bytes()for path in paths]
    check(before==after and before.count(b'\n')==214724 and
          before.splitlines()[-1].startswith(b'214723 B5D 05A 240 208 '),'Lost Sarah route')
    for tick in [*route.walk_shots(False),214724]:
        left,right=[(path/f't{tick}.png').read_bytes()for path in paths]
        check(left==right,'New differences before the pub')
    return dict(frames=214724,screens=len(route.walk_shots(False))+1)


def record():
    from . import hibiscus_shadow_probe as guard
    image=read()
    print(walk(),flush=True)
    h.j.fight.fight(FINAL/'outpost',image)
    print(h.j.fight.verify(FINAL/'outpost',image),flush=True)
    primula_probe.record(FINAL,image,s.event(s.parent()))
    print(primula_probe.verify(FINAL,image,s.event(s.parent())),flush=True)
    guard.record(FINAL/'guard',image)
    print(guard.verify(FINAL/'guard',image),flush=True)
    h.c.record_checks(FINAL,image)


def replay():
    cart=read()
    h.j.s.v.repair.a.record(FINAL/'repair',cart)
    h.j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)
    h.door.run.capture_all(FINAL/'shadow',cart)


def safety():
    import json
    old=h.j.s.v.prev.prev
    cart=read()
    data=fields()
    result=old.p.l.iris.check_matrix(FINAL,cart,SHA,data,kitchen=True)
    result['high_edges']=old.qc.run.k.check_edges(FINAL/'edges',cart)
    prior=json.loads((h.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=172,probes=604677)),
          'Changed Aster compatibility matrix')
    h.c.verify_edges(FINAL,data)
    return result
