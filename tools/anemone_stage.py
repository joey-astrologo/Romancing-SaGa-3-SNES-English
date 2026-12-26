"""Verify Petunia plus the three Gon rescue scripts and export the private patch."""
import argparse
import json
from . import anemone as a, anemone_check as proof, petunia_stage as prior
from .remaster import check

p,r,F,patch=a.petunia,a.r,a.FINAL,prior.patch


def entries():
    return [dict(events=[0x57c,0x57d,0x57e],records=[52698,*a.SOURCES,52828])]


def checks(cart):
    base=p.read()
    info=a.layer(base)
    check(sorted(info['events'])==entries()[0]['events'],'Changed Gon scope')
    first=p.a.s.event(p.a.s.parent())
    extra=p.s.event(p.a.read())['marks']+info['marks']
    reader=p.a.primula_probe.verify(F,cart,first,extra=extra)
    bitmap=dict(a.p.edits(a.p.j.read(),first['marks']+extra))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap and len(first['marks']+extra)==360,'Changed 4F map')
    profiles=a.fields()
    old=p.h.j.s.v.prev.prev
    matrix=old.p.l.iris.check_matrix(F,cart,a.SHA,profiles,kitchen=True)
    matrix['high_edges']=old.qc.run.k.check_edges(F/'edges',cart)
    previous=json.loads((p.ROOT/'verified.json').read_text())['safety']
    check(matrix==dict(previous,routing=dict(previous['routing'],sha256=a.SHA,added=176)),
          'Changed compatibility results')
    p.h.c.verify_edges(F,profiles)
    return dict(reader=reader,safety=matrix)


def verify():
    cart=a.read()
    check(cart==a.combined()and p.read()==p.build()[-1],'Changed Anemone')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,a.SHA)
    check(r.sha(encoded)==a.IPS and patch.apply(source,encoded)==cart,'Wrong Anemone IPS')
    return dict(source=r.sha(source),parent=p.SHA,sha256=a.SHA,patch=a.IPS,fields=entries(),
                gon=proof.verify(),**prior.prior.controls(cart,F,a.SHA,p.ROOT),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (a.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),a.read(),a.SHA,'Anemone'),sep='\n')
    print(result['gon'])
