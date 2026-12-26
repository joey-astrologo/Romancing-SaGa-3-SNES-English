"""Vanguard residents and the two unarmed commands."""
from . import cumin
from . import cherimoya as parent,foxglove_vanguard as town,buckthorn_arms as combat
from . import acacia_pool as pool,alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'pomelo'


def layers():
    return [town.event(town.parent.read())]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    if exclude=='town':
        return combat.apply(cart)
    changes=layers()[0]['edits']
    source=town.parent.read()
    check(all(cart[a:a+len(d)]==source[a:a+len(d)]for a,d in changes),'Occupied Vanguard space')
    before=f.c.q.yew.join(cart,source,changes)
    if exclude=='battle':
        return before
    image=combat.apply(before)
    check(image==f.c.q.yew.join(combat.apply(cart),source,changes),'Vanguard battle overlap')
    return image


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Pomelo')
    return cart


def story():
    from . import foxglove_vanguard_run as u
    u.paired(FINAL/'town',build('town'),read())


def battle():
    from . import buckthorn_arms_run as u
    args=(FINAL/'battle',build('battle'),read())
    u.record(*args)
    u.entry(*args)
    u.assisted(*args)


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    pool.probe.run.probe(FINAL/'pool',read())


SHA='8a793e0553396cc2fca352930057b290cd0e1c08429c78ceea1bd98e721b80a2'
IPS='5b291235f772359038fec3972378bbac5b335da526f2ee9d69a390eab6fca516'
FINAL=ROOT/SHA[:8]


def extension():
    combat.t.extension(FINAL/'extended',read())
