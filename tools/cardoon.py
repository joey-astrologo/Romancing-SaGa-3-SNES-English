"""Julian’s Broadsword with clock-matched bow and sword paths."""
from . import cumin
from . import gentian as parent,balsam_ten as combat
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'cardoon'


def layers():
    return []


def fields():
    return parent.fields()


def build():
    return combat.apply(parent.read())


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Cardoon')
    return cart


def battle():
    combat.extension(FINAL/"extended",read())
    area=FINAL/'battle'
    combat.record(area,parent.read(),read())
    combat.assisted(area,parent.read(),read(),workers=2)


def safety():
    parent.parent.parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.parent.parent.safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    parent.parent.parent.pool.probe.run.probe(FINAL/'pool',read())


SHA='fa1a9ffcfed241d03a119cb3fa881a6ac21a73c0617f3726f5e7622787a45cb8'
IPS='0609322abaf6911ed3fd3ee8eeb7c018d18c66b59cbbaa443b07993c1b19f9e7'
FINAL=ROOT/SHA[:8]
