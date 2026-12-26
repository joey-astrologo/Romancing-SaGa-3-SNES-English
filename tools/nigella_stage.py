"""Validate the joined Loanne and Old Town visits and the full dungeon walk."""
import argparse
import json
from . import nigella as n, anemone_stage as prior, foxglove_check, orchid_staff_check, gon_check
from .remaster import check

a,p,r,F,patch=n.a,n.p,n.r,n.FINAL,prior.patch


def entries():
    return [dict(events=[0x54f,0x550,0x551,0x554],
                 records=[66505,66544,66637,*[k for k,v in n.g.PAGES.items()if v]]),
            dict(events=sorted(n.s.LINES),records=list(n.s.RECORDS))]


def checks(cart):
    info=n.layer(a.read())
    check(set(info['events'])=={k for b in entries()for k in b['events']},'Changed scope')
    first=p.a.s.event(p.a.s.parent())
    extra=p.s.event(p.a.read())['marks']+a.layer(p.read())['marks']+info['marks']
    reader=p.a.primula_probe.verify(F,cart,first,extra=extra)
    bitmap=dict(a.p.edits(a.p.j.read(),first['marks']+extra))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap and len(set(first['marks']+extra))==1062,'Wrong markers')
    profiles=n.fields()
    old=p.h.j.s.v.prev.prev
    matrix=old.p.l.iris.check_matrix(F,cart,n.SHA,profiles,kitchen=True)
    matrix['high_edges']=old.qc.run.k.check_edges(F/'edges',cart)
    previous=json.loads((a.ROOT/'verified.json').read_text())['safety']
    check(matrix==dict(previous,routing=dict(previous['routing'],sha256=n.SHA,added=188)),
          'Changed compatibility results')
    p.h.c.verify_edges(F,profiles)
    return dict(reader=reader,safety=matrix)


def verify():
    cart=n.read()
    check(cart==n.build()and a.read()==a.combined(),'Changed Nigella or Anemone')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,n.SHA)
    check(r.sha(encoded)==n.IPS and patch.apply(source,encoded)==cart,'Wrong Nigella IPS')
    staff=orchid_staff_check.verify()
    check(staff['frames']==13095 and staff['messages']==12,'Wrong staff reference')
    return dict(source=r.sha(source),parent=a.SHA,sha256=n.SHA,patch=n.IPS,fields=entries(),
                muse=foxglove_check.verify(F/'muse',control=a.read(),image=cart,reference=foxglove_check.ROOT),
                staff=orchid_staff_check.joined(F/'staff',cart,n.SHA),
                journey=gon_check.verify(F,a.SHA,n.SHA),
                **prior.prior.prior.controls(cart,F,n.SHA,a.ROOT),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (n.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),n.read(),n.SHA,'Nigella'),sep='\n')
    print(result['muse'],result['staff'],result['journey'])
