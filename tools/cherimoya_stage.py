"""Verify the ship reunion and business names in the same image."""
import argparse
import json
from . import cherimoya as u,flax_stage as shared,larkspur_storm_check as ship
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.ship.BOUNDS),records=sorted(u.ship.LINES))]


def verify(*,export=False):
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Different Cherimoya parent')
    stock=r.rom_bytes()
    encoded=patch.encode(stock,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(stock,encoded)==cart,'Different Cherimoya IPS')
    ship_reference=ship.verify()
    joined=ship.joined(F/'ship',cart,u.SHA)
    check((F/'repair/long/field.tsv').read_bytes()==(u.parent.FINAL/'repair/long/field.tsv').read_bytes(),
          'Changed Thomas gameplay')
    area=F/'trade'
    choice=u.trade.verify(area,u.build('trade'),cart)
    page=u.trade.render(area,choice)
    if export:
        (area/'index.html').write_text(page)
    check((area/'index.html').read_text()==page,'Different business gallery')
    return dict(source=r.sha(stock),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                trade=choice,ship=joined,standalone=ship_reference,names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,u.fields(),u.parent.ROOT,2027,7069,372))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=verify(export=args.stage)
    (u.ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Cherimoya'),sep='\n')
    print(data['trade'],data['ship'])
