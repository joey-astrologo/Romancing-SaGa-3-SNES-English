"""Verify three field layers on the same Periwinkle image and rebuild its private IPS."""
import argparse
import json
from . import periwinkle as u, flax_stage as shared, verbascum_check as ports
from . import larkspur_quarters_check as rooms, foxglove_rumor_check as news
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.ports.EVENTS.values()),records=sorted(x for row in u.ports.LINES.values()for x in row)),
            dict(events=sorted(u.news.LINES),records=sorted(u.news.LINES.values())),
            dict(events=sorted(u.rooms.JOBS),records=sorted(u.rooms.PAGES))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-3:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,3947,272))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Periwinkle parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Periwinkle IPS')
    for name,mod in [('ports',ports),('news',news)]:
        path=F/name
        check((path/'index.html').read_text()==mod.gallery(path),'Changed gallery '+name)
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                ports=ports.verify(F/'ports',control=u.build(0x62b),image=cart),
                thresholds=ports.boundaries(),
                news=news.verify(F/'news',control=u.build(0x8b8),image=cart),
                rooms=rooms.joined(F/'palace',cart,u.SHA),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Periwinkle'),sep='\n')
    print(result['ports'],result['rooms'],result['news'])
