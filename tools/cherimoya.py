"""Live business headings and the two reunions on board."""
from . import cumin
from . import cassava as parent,larkspur_storm as ship,teak_suffix as trade
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'cherimoya'


def layers():
    return [ship.event(ship.parent())]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    edits=layers()[0]['edits']
    source=ship.parent()
    check(all(cart[a:a+len(d)]==source[a:a+len(d)]for a,d in edits),'Reunion collision')
    before=f.c.q.yew.join(cart,cart,edits)
    if exclude=='trade':
        return before
    image=trade.build(before)
    check(image==f.c.q.yew.join(trade.build(cart),cart,edits),'Ship and business overlap')
    return image


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Cherimoya')
    return cart


def business():
    trade.study(FINAL/'trade',build('trade'),read())


def names():
    trade.record(FINAL/'trade/selected',read())


def story():
    from . import larkspur_storm_run as u
    u.record(FINAL/'ship',read())


def safety():
    parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    parent.pool.probe.run.probe(FINAL/'pool',read())


SHA='00475eb31525cfbcc7091644481c17ca77f3ef76a58219dceadaf298868b78c4'
IPS='a51bbcbad5de3df4c929cb519b2ca4259d37df394105ed4ad0427eedd9a27c1a'
FINAL=ROOT/SHA[:8]
