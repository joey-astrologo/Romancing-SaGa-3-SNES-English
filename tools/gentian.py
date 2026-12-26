"""Four artisan recruits plus the Pidona business choices."""
from . import cumin
from . import hyssop as parent,foxglove_smiths as town,teak_labels as trade
from .remaster import check

r,f=parent.r,parent.f
ROOT=r.WORK/'gentian'


def layers():
    return [town.event(town.parent.read())]


def fields():
    return parent.fields()+layers()


def build(exclude=None):
    cart=parent.read()
    if exclude=='town':
        return trade.build(cart)
    edits=layers()[0]['edits']
    source=town.parent.read()
    check(all(cart[a:a+len(d)]==source[a:a+len(d)]for a,d in edits),'Smith collision')
    before=f.c.q.yew.join(cart,cart,edits)
    if exclude=='trade':
        return before
    image=trade.build(before)
    check(image==f.c.q.yew.join(trade.build(cart),cart,edits),'Artisan and trade overlap')
    return image


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Gentian')
    return cart


def business():
    from . import teak_run,teak_check
    folder=FINAL/'trade'
    before=build('trade')
    teak_run.run(folder,before,read())
    teak_check.verify(folder,before,read())


def story():
    from . import foxglove_smiths_run as u,foxglove_smiths_check as q
    area=FINAL/'smiths'
    u.paired(area,build('town'),read())
    (area/'index.html').write_text(q.gallery(area))
    saves()


def saves():
    from . import foxglove_smiths_save as s
    area=FINAL/"smiths"
    s.record(area,build("town"),False)
    s.record(area,read(),True)


def safety():
    parent.parent.safeguards.record_safety(FINAL,read())


def replay():
    parent.parent.safeguards.record_controls(FINAL,read())
    from . import replay_storage
    replay_storage.share(FINAL/'routes',parent.FINAL/'routes')


def storage():
    parent.parent.pool.probe.run.probe(FINAL/'pool',read())


SHA='d654ff7d85ea912ed9dab4e5f144763086a571db99449829e178cd70e06f8617'
IPS='47dabdcb5e8836139d29bceb469d2cc45f369ee3e2ef5386b4505b974f77e2e7'
FINAL=ROOT/SHA[:8]
