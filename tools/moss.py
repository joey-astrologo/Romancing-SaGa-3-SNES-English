"""The dark room, with and without the Minstrel, on Acacia."""
from . import acacia as parent, acacia_pool as pool, larkspur_dark as dark
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'moss'


def layers():
    return [dark.event(dark.parent())]


def fields():
    return parent.fields()+layers()


def build():
    source=dark.parent()
    check(r.sha(dark.build(source))=='e674cacaf82056e24d378a6eedcd9b269d4969286802dfe39c4656e7448d7b48',
          'Changed dark room trial')
    cart=pool.install(parent.read())
    edits=layers()[0]['edits']
    for addr,data in edits:
        check(cart[addr:addr+len(data)]==source[addr:addr+len(data)],'Overlapping cave data')
    image=f.c.q.yew.join(cart,cart,edits)
    pool.p.validate(image,layers()[0]['marks'])
    return image


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Moss')
    return cart


def story():
    from . import larkspur_dark_run as room
    room.record(FINAL/'room',read())


def safety():
    parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.safeguards.record_controls(FINAL,read())


def storage():
    pool.probe.run.probe(FINAL/'pool',read())



SHA='dec615fd8fea2e1c872827210485e34c5af8d94964ef2eb048e8a025d5c51a5c'
IPS='c0420d93017ae692e2943b992007cb802e747ffb4f51737ec89f555c5ef35f38'
FINAL=ROOT/SHA[:8]
