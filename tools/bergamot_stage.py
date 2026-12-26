"""Verify Julian’s Broadsword and the opening business choices in the same image."""
import argparse
import json
from . import bergamot as u,flax_stage as shared,teak_check as trade
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    # Battle and business slots are separate from field script coverage.
    return []


def verify(*,export=False):
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Different Bergamot parent')
    stock=r.rom_bytes()
    encoded=patch.encode(stock,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(stock,encoded)==cart,'Different Bergamot IPS')
    folder=F/'battle'
    measure=u.combat.publish if export else u.combat.verify
    battle=measure(folder,u.build('battle'),cart,long=F/'repair/long')
    check((folder/'index.html').read_text()==u.combat.render(folder,battle)and
          json.loads((folder/'results.json').read_text())==json.loads(json.dumps(battle)),'Changed Broadsword proof')
    area=F/'trade'
    choice=trade.verify(area,u.build('trade'),cart)
    page=trade.render(area,root=area)
    if export:
        (area/'index.html').write_text(page)
    check((area/'index.html').read_text()==page,'Different business gallery')
    return dict(source=r.sha(stock),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                trade=choice,battle=battle,names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,u.fields(),u.parent.ROOT,2027,7069,353))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=verify(export=args.stage)
    (u.ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Bergamot'),sep='\n')
    print(data['trade'],data['battle']['video'])
