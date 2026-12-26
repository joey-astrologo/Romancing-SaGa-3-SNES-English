"""Broadsword on the fixed bow dispatch, plus the Pidona business choices."""
from . import cumin
from . import hyssop as parent,balsam_exact as combat,teak_labels as trade
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'bergamot'


def layers():
    return []


def fields():
    return parent.fields()


def build(exclude=None):
    cart=parent.read()
    if exclude=='battle':
        return trade.build(cart)
    before=combat.apply(cart)
    if exclude=='trade':
        return before
    image=trade.build(before)
    check(image==combat.apply(trade.build(cart)),'Broadsword and trade overlap')
    return image


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Bergamot')
    return cart


def story():
    from . import teak_run,teak_check
    folder=FINAL/'trade'
    before=build('trade')
    teak_run.run(folder,before,read())
    teak_check.verify(folder,before,read())


def battle():
    area=FINAL/'battle'
    before=build('battle')
    combat.record(area,before,read())
    combat.assisted(area,before,read(),workers=2)


def safety():
    parent.parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.parent.safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    parent.parent.pool.probe.run.probe(FINAL/'pool',read())


SHA='1e67fe7ec298dcb75f4b96b68e64e560cdcfbe792b83389c52730b1268502e95'
IPS='642c767be72efc744035315949d9dae0700618cddd2f3fdb5788fb2fbe9efeae'
FINAL=ROOT/SHA[:8]
