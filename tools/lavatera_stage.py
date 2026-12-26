"""Check both field layers, the live-name branch and Sarah's battles before export."""
import argparse
import json
from . import lavatera as u, nigella_stage as previous, aster_stage, dogrose_check as battle
from . import foxglove_follow_check as visit, taftan_square_check as town, taftan_square_probe as names
from .remaster import check

a,p,r,F,patch=u.a,u.p,u.r,u.FINAL,previous.patch
n=u.n


def entries():
    return [dict(events=[0x553],records=[66671,66722,66775,66787]),
            dict(events=list(range(0x459,0x465)),records=list(u.square.PAGES))]


def checks(cart):
    info=u.layer(n.read())
    check(set(info['events'])=={k for b in entries()for k in b['events']},'Wrong field set')
    first=p.a.s.event(p.a.s.parent())
    extra=p.s.event(p.a.read())['marks']+a.layer(p.read())['marks']+n.layer(a.read())['marks']+info['marks']
    reader=p.a.primula_probe.verify(F,cart,first,extra=extra)
    bitmap=dict(a.p.edits(a.p.j.read(),first['marks']+extra))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap and len(set(first['marks']+extra))==1755,'Changed 4F map')
    profiles=u.fields()
    old=p.h.j.s.v.prev.prev
    matrix=old.p.l.iris.check_matrix(F,cart,u.SHA,profiles,kitchen=True)
    matrix['high_edges']=old.qc.run.k.check_edges(F/'edges',cart)
    prior=previous_data()['safety']
    check(matrix==dict(prior,routing=dict(prior['routing'],sha256=u.SHA,added=201)),
          'Changed compatibility results')
    p.h.c.verify_edges(F,profiles)
    return dict(reader=reader,safety=matrix)


def previous_data():
    return json.loads((n.ROOT/'verified.json').read_text())


def verify():
    before,cart=u.build()
    check(cart==u.read()and n.read()==n.build(),'Wrong Lavatera')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Lavatera IPS')
    return dict(source=r.sha(source),parent=n.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                visitors=visit.verify(F/'visitors',control=n.read(),image=cart,reference=visit.ROOT),
                square=town.joined(F/'town',cart,u.SHA),names=names.verify_extra(F/'town',cart),
                battle=battle.verify(F/'battle',before,cart),
                **aster_stage.controls(cart,F,u.SHA,n.ROOT),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Lavatera'),sep='\n')
    print(result['visitors'],result['square'],result['battle']['walk'])
