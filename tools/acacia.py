"""Ryblov, House Rzhyev, and the Zweig buyer on verified Daisy."""
from . import daisy as parent, foxglove_ryblov as town, foxglove_family as family
from . import zweig_offer as live, alyssum as safeguards
from .remaster import check

r,f,t=parent.r,parent.f,live.u
ROOT=r.WORK/'acacia'


def layers():
    return [town.event(town.parent.read()),family.event(family.parent.read()),t.event(t.parent.read(),dynamic=True)]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    edits=[]
    for part,source in zip(layers(),(town.parent.read(),family.parent.read(),t.parent.read())):
        if exclude in part['events']:
            continue
        group=part['edits']+(live.reader(source)if 0x5a6 in part['events']else [])
        for addr,data in group:
            check(cart[addr:addr+len(data)]==source[addr:addr+len(data)],'Overlapping field data')
            edits.append((addr,data))
    edits.sort()
    check(all(a+len(d)<=b for (a,d),(b,_)in zip(edits,edits[1:])),'Overlap')
    return f.c.q.yew.join(cart,cart,edits)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Acacia')
    return cart


def story():
    from . import foxglove_ryblov_check as q,foxglove_family_check as z
    for name,mod,event in [('town',q,0x6fb),('family',z,0x709)]:
        path=FINAL/name
        mod.u.paired(path,build(event),read())
        (path/'index.html').write_text(mod.gallery(path))


def buyer():
    from . import zweig_buyer_run as m,zweig_buyer_taps as taps
    image=read()
    control=build(0x5a6)
    m.paired(FINAL/'buyer',control,image)
    taps.record(FINAL/'buyer',control,image,taps.DELAYS)


def names():
    from . import amaranth
    amaranth.record_names(FINAL,build(0x5a6),read())


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='b149916675261a27effa574531b1d1b6f5cc5a5405e70656a6d3add648999c50'
IPS='9194e7d9d677e0fda8d2ef05e3e1dfd09ea7379aa58d4ebdbfd29d488ce24cfe'
FINAL=ROOT/SHA[:8]
