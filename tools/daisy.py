"""All three treasure rewards in the dream, then two audiences in Loanne."""
from . import violet as parent, foxglove_rewards as rewards, larkspur_return as palace, alyssum as safeguards
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'daisy'


def layers():
    return [rewards.event(rewards.g.read()),palace.event(parent.read())]


def fields():
    old=parent.fields()
    retired=[part for part in old if 0x56c in part['events']]
    check(len(retired)==1 and set(retired[0]['events'])=={0x56c}and len(retired[0]['marks'])==107,
          'Unexpected Geranium group')
    return [part for part in old if 0x56c not in part['events']]+layers()


def build(exclude=None):
    cart=parent.read()
    old=rewards.g.layers()[1]
    prior=rewards.g.parent.read()
    edits=[]
    if exclude!=0x56b:
        # Replace the Geranium selector and restore its superseded body and bitmap.
        for addr,data in old['edits']:
            check(cart[addr:addr+len(data)]==data,'Changed old receipt')
            if addr!=rewards.bag.f.slot(0x56c):
                edits.append((addr,prior[addr:addr+len(data)]))
    for group,source in zip(layers(),(rewards.g.read(),cart)):
        if exclude in group['events']:
            continue
        for addr,data in group['edits']:
            check(cart[addr:addr+len(data)]==source[addr:addr+len(data)],'Overlapping data')
            edits.append((addr,data))
    edits.sort()
    check(all(a+len(d)<=stop for (a,d),(stop,_)in zip(edits,edits[1:])),'Overlap')
    return f.c.q.yew.join(cart,cart,edits)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Daisy')
    return cart


def story():
    from . import foxglove_rewards_check as c,larkspur_return_run as m
    m.record(FINAL/'palace',read())
    path=FINAL/'chests'
    rewards.paired(path,build(0x56b),read())
    print(c.verify(path,control=build(0x56b),image=read()))
    (path/'index.html').write_text(c.gallery(path))


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='c475dc0ad06d1f08d85099e15059750603faaf1afb5494704c7ea77b1799556e'
IPS='f845c8475af32161704e6f426da3b0d64d2e921a8c343596f6e5eede4ec493f6'
FINAL=ROOT/SHA[:8]
