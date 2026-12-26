"""Verify the Monika wedding voyage."""
import argparse
import json
from . import hyssop as u,flax_stage as shared,larkspur_ship_check as ship
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.ship.BOUNDS),records=sorted(u.ship.TEXT))]


def checks(cart):
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,7069,353))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Hyssop parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Hyssop IPS')
    original=ship.verify()
    area=ship.joined(F/'ship',cart,u.SHA)
    check(area==dict(visits=6,frames=16330,screens=23),'Wrong voyage replay')
    check((F/'repair/long/field.tsv').read_bytes()==(u.parent.FINAL/'repair/long/field.tsv').read_bytes(),
          'Different Thomas gameplay')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                ship=area,standalone=original,**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Hyssop'),sep='\n')
    print(result['ship'])
