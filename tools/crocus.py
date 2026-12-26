"""Staying with Muse in Pidona, including the earlier bedside selector."""
import json
from . import jonquil as j, pidona_watch_run as w
from .remaster import check

r=j.r
ROOT=r.WORK/'crocus'
SHA='78d4b0f52185436f8640cd0834dd2a34740bd2a13fa721fbe501b3672f89ff9c'
IPS='280053e8d740ea1324105f99e7f81d510d9d5994c4362ec2b9f4bee1b501350a'
FINAL=ROOT/SHA[:8]


def build():
    base=j.read()
    info=w.g.event(base)
    image=j.s.v.prev.yew.join(base,base,info['edits'])
    check(r.sha(image)==SHA==w.SHA and base[0x430000:0x440000]==image[0x430000:0x440000],
          'Unexpected bedside overlay')
    return image


def fields():
    return [*j.fields(),w.g.event(j.read())]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Crocus image')
    return cart


def pilot():
    cart=build()
    FINAL.mkdir(parents=True)
    with (FINAL/'test.sfc').open('xb')as out:
        out.write(cart)
    j.fight.fight(FINAL/'outpost',cart)
    print(j.fight.verify(FINAL/'outpost',cart),flush=True)


def record():
    record_checks(FINAL,read())


def record_checks(folder,cart):
    from . import sycamore,kalmia_probes,quince_run
    from concurrent.futures import ThreadPoolExecutor
    j.fight.verify(folder/'outpost',cart)
    with ThreadPoolExecutor(2)as pool:
        job=pool.submit(sycamore.save_matrix,folder,cart)
        quince_run.probe(folder/'bank',cart)
        kalmia_probes.edges(folder/'edges',cart)
        job.result()


def safety():
    cart=read()
    old=j.s.v.prev.prev
    result=old.p.l.iris.check_matrix(FINAL,cart,SHA,fields(),kitchen=True)
    result['high_edges']=old.qc.run.k.check_edges(FINAL/'edges',cart)
    prior=json.loads((j.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=167)),
          'Changed compatibility matrix')
    verify_edges(FINAL,fields())
    return result


def replay():
    cart=read()
    j.s.v.repair.a.record(FINAL/'repair',cart)
    j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)


def verify_edges(folder,batches):
    """The bank 55 fixture also reads all the other bank numbers at those same offsets."""
    from . import kalmia_probes as k
    marks={pc for batch in batches for pc in batch['marks']}
    expected=bytearray((j.FINAL/'edges/routes.bin').read_bytes())
    for bank in (0x4d,0x4f,0x73,0x75):
        for i,a in enumerate(k.EDGES):
            for jdx,mode in enumerate(k.MODES):
                idx=(bank*len(k.EDGES)+i)*len(k.MODES)+jdx
                expected[idx]=48+int(mode<16 and (bank<<16|a)in marks)
    check((folder/'edges/routes.bin').read_bytes()==expected,'Wrong cross-bank marker edge')
