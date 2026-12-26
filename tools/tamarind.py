"""Stanley residents, pub and map reports."""
from . import cumin
from . import purslane as parent,foxglove_stanley as town
from . import acacia_pool as pool, alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'tamarind'


def layers():
    return [town.event(parent.read())]


def fields():
    return parent.fields()+layers()


def build():
    return town.build(parent.read())


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Tamarind')
    return cart


def story():
    from . import foxglove_stanley_run as u
    from . import foxglove_stanley_check as q
    area=FINAL/'stanley'
    u.paired(area,parent.read(),read())
    (area/'index.html').write_text(q.gallery(area))


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())


def storage():
    pool.probe.run.probe(FINAL/'pool',read())


SHA='64b0a1b471a24e3c54168409898e65270e2dff35bb2c13420373d172618b61f5'
IPS='1e42777c39e86f151cc8528ddf473fb874c1daefa3c4d8d568f989ec5d9a705f'
FINAL=ROOT/SHA[:8]
