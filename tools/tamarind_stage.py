"""Verify the Stanley conversations."""
import argparse
import json
from . import tamarind as u,flax_stage as shared,foxglove_stanley_check as town
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.town.LINES),records=sorted(u.town.PAGES))]


def checks(cart):
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,7069,347))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Tamarind parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Tamarind IPS')
    path=F/'stanley'
    area=town.verify(path,control=u.parent.read(),image=cart)
    check((path/'index.html').read_text()==town.gallery(path),'Changed Stanley gallery')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                town=area,**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Tamarind'),sep='\n')
    print(result['town'])
