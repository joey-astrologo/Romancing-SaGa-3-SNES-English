"""All three dream chests and the five-cell sword commands."""
from . import violet as parent, foxglove_rewards as rewards, campanula_rows as combat,alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'zinnia'


def layers():
    return [rewards.event(rewards.g.read())]


def fields():
    # 56C was the only entry in this Geranium group. Its old markers are retired too.
    old=parent.fields()
    retired=[part for part in old if 0x56c in part['events']]
    check(len(retired)==1 and set(retired[0]['events'])=={0x56c}and len(retired[0]['marks'])==107,
          'Unexpected Geranium group')
    return [part for part in old if 0x56c not in part['events']]+layers()


def build(exclude=None):
    cart=parent.read()
    if exclude==0x56b:
        return combat.apply(cart)
    old=rewards.g.layers()[1]
    prior=rewards.g.parent.read()
    source=rewards.g.read()
    edits=[]
    for addr,data in old['edits']:
        check(cart[addr:addr+len(data)]==data,'Changed old receipt')
        if addr!=rewards.bag.f.slot(0x56c):
            edits.append((addr,prior[addr:addr+len(data)]))
    for addr,data in layers()[0]['edits']:
        check(cart[addr:addr+len(data)]==source[addr:addr+len(data)],'Overlapping chest data')
        edits.append((addr,data))
    edits.sort()
    check(all(a+len(d)<=stop for (a,d),(stop,_)in zip(edits,edits[1:])),'Overlap')
    before=f.c.q.yew.join(cart,cart,edits)
    if exclude=='battle':
        return before
    after=combat.apply(before)
    check(after==f.c.q.yew.join(combat.apply(cart),cart,edits),'Battle collision')
    return after


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Zinnia')
    return cart


def story():
    from . import foxglove_rewards_check as c
    path=FINAL/'chests'
    rewards.paired(path,build(0x56b),read())
    print(c.verify(path,control=build(0x56b),image=read()))
    (path/'index.html').write_text(c.gallery(path))


def battle():
    from . import campanula_run as u, campanula_check as c
    root=FINAL/'battle'
    before=build('battle')
    u.record(root,before,read())
    u.assisted(root/'probes',before,read())
    print(c.publish(root,before,read()))


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='cea109803c5c807457ebff37b8fe29a075258cbdacc1760ba5c1631c5aeff281'
IPS='72f3a496c89bbe85ef5d65ff659790e77a56f2e60ff48accc12f5cc124cbbe36'
FINAL=ROOT/SHA[:8]
