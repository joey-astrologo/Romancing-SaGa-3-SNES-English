"""Verify Wilmington and the voyage to Zweig in the same image."""
import argparse
import json
from . import cassava as u,flax_stage as shared,larkspur_guardian_check as ship,foxglove_wilmington_check as town
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.town.LINES),records=sorted(k for row in u.town.LINES.values()for k,_,_ in row)),
            dict(events=sorted(u.ship.BOUNDS),records=sorted(u.ship.LINES))]


def verify(*,export=False):
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Different Cassava parent')
    stock=r.rom_bytes()
    encoded=patch.encode(stock,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(stock,encoded)==cart,'Different Cassava IPS')
    profiles=u.fields()
    check([sorted(part['events'])for part in profiles[-2:]]==[k['events']for k in entries()],'Wrong scripts')
    folder=F/'town'
    office=town.verify(folder,control=u.build(0x725),image=cart)
    if export:
        (folder/'index.html').write_text(town.gallery(folder))
    check((folder/'index.html').read_text()==town.gallery(folder),'Changed town gallery')
    standalone=ship.verify()
    check(ship.fast()==(28,8,2),'Unexpected early tap')
    voyage=ship.joined(F/'ship',cart,u.SHA)
    check((F/'repair/long/field.tsv').read_bytes()==(u.parent.FINAL/'repair/long/field.tsv').read_bytes(),
          'Changed Thomas gameplay')
    return dict(source=r.sha(stock),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                ship=voyage,town=office,standalone=standalone,names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,7069,370))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=verify(export=args.stage)
    (u.ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Cassava'),sep='\n')
    print(data['town'],data['ship'])
