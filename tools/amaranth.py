"""Zweig's animal buyer with live Bold prices."""
from . import lily as parent, zweig_offer as live, alyssum as safeguards
from .remaster import check

r,f,t=parent.r,parent.f,live.u
ROOT=r.WORK/'amaranth'


def layers():
    return [t.event(t.parent.read(),dynamic=True)]


def fields():
    return parent.fields()+layers()


def build():
    cart=parent.read()
    source=t.parent.read()
    edits=sorted(layers()[0]['edits']+live.reader(source))
    check(all(a+len(d)<=b for (a,d),(b,_)in zip(edits,edits[1:])),'Buyer overlay collision')
    for addr,data in edits:
        check(cart[addr:addr+len(data)]==source[addr:addr+len(data)],'Overlapping buyer data')
    return f.c.q.yew.join(cart,cart,edits)


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Amaranth')
    return cart


def story():
    from . import zweig_buyer_run as m
    m.paired(FINAL/'buyer',parent.read(),read())
    from . import zweig_buyer_taps as taps
    taps.record(FINAL/"buyer",parent.read(),read(),taps.DELAYS)


def names():
    record_names(FINAL,parent.read(),read())


def record_names(folder,control,trial):
    from . import cress_run as c
    a=c.b.prior.assist
    with c.ThreadPoolExecutor(3)as pool:
        jobs=[]
        for side,image in [('base',control),('trial',trial)]:
            root=folder/'names'/side
            jobs.extend(pool.submit(c.assisted,root/'kitchen'/str(i)/name,image,i,name)
                        for i,name in c.cases())
            jobs.extend(pool.submit(c.prior.t.assisted,root/'guards'/str(i)/name,image,i,name)
                        for i,names in c.prior.t.NAMES.items()for name in names)
            jobs.extend(pool.submit(a.capture,root/'palace',image,role,name,True)
                        for role,name in a.cases())
        for job in jobs:
            job.result()


def safety():
    safeguards.record_safety(FINAL,read())


def replay():
    safeguards.record_controls(FINAL,read())



SHA='bad99e19b72cdcfec4e3b456875864ad3d1f686e2d643b8c6b946aba38c38084'
IPS='4c0c2663af4f39d862b2a47118c3da57ccb936f8e4402562f6ad0fd8053d509d'
FINAL=ROOT/SHA[:8]
