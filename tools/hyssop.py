"""Monika’s wedding voyage from the deck to the cargo hold."""
from . import cumin
from . import tamarind as parent,larkspur_ship as ship
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'hyssop'


def layers():
    return [ship.event(ship.parent.read())]


def fields():
    return parent.fields()+layers()


def build():
    prev=ship.parent.read()
    cart=parent.read()
    edits=layers()[0]['edits']
    check(all(cart[a:a+len(raw)]==prev[a:a+len(raw)]for a,raw in edits),'Ship collision')
    return f.c.q.yew.join(cart,cart,edits)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Hyssop')
    return cart


def story():
    from . import larkspur_ship_run as u
    u.record(FINAL/'ship',read())


def safety():
    parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    parent.pool.probe.run.probe(FINAL/'pool',read())


SHA='ec788a418658d326db4aab2f1018beb5992408bd244e8ca4fa7f4bae309107c8'
IPS='633604200b3ab57ac82bf89fab7223b6322403c6a11abe44ce9986b6c75e82b1'
FINAL=ROOT/SHA[:8]
