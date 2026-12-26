"""Verify the bard, the chests and the cumulative Geranium image."""
import argparse
import json
from . import geranium as u,flax_stage as shared,larkspur_cave_check as cave,foxglove_chest_check as chest
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.cave.JOBS),records=sorted(u.cave.LINES)),
            dict(events=[0x56c],records=list(u.chest.LINES[0x56c]))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-2:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,5089,291))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Geranium parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Geranium IPS')
    path=F/'chest'
    check((path/'index.html').read_text()==chest.gallery(path),'Changed chest gallery')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                chest=chest.verify(path,control=u.build(0x56c),image=cart),
                cave=cave.joined(F/'cave',cart,u.SHA),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Geranium'),sep='\n')
    print(result['cave'],result['chest'])
