"""Compare the unarmed list and Vanguard on the same cartridge."""
import argparse
import json
from . import pomelo as u,flax_stage as shared,buckthorn_arms_check as battle,foxglove_vanguard_check as town
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.town.LINES),records=sorted(k for row in u.town.LINES.values()for k,_,_ in row))]


def verify(*,export=False):
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Different Pomelo parent')
    stock=r.rom_bytes()
    encoded=patch.encode(stock,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(stock,encoded)==cart,'Different Pomelo IPS')
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Wrong scripts')
    folder=F/'town'
    visits=town.verify(folder,control=u.build('town'),image=cart)
    if export:
        (folder/'index.html').write_text(town.gallery(folder))
    check((folder/'index.html').read_text()==town.gallery(folder),'Changed town gallery')
    thomas=battle.t.e.thomas(F/'repair/long',cart)
    later=battle.t.extended(F/'extended',cart)
    check((F/'repair/long/field.tsv').read_bytes()==(u.parent.FINAL/'repair/long/field.tsv').read_bytes(),
          'Changed Thomas gameplay')
    area=F/'battle'
    measure=battle.publish if export else battle.verify
    moves=measure(area,u.build('battle'),cart)
    check((area/'index.html').read_text()==battle.render(area,moves),'Changed unarmed gallery')
    return dict(source=r.sha(stock),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                battle=moves,town=visits,thomas=thomas,later=later,names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,7069,387))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=verify(export=args.stage)
    (u.ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Pomelo'),sep='\n')
    print(data['town'],data['battle']['frames'],data['battle']['changed'])
