"""Verify four workshop recruits and the opening business choices in the same image."""
import argparse
import json
from . import gentian as u,flax_stage as shared,teak_check as trade,foxglove_smiths_check as town
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    # Count the four conversations, excluding the internal helper.
    return [dict(events=sorted(u.town.LINES),records=sorted(k for row in u.town.LINES.values() for k in row))]


def verify(*,export=False):
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Different Gentian parent')
    stock=r.rom_bytes()
    encoded=patch.encode(stock,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(stock,encoded)==cart,'Different Gentian IPS')
    folder=F/'smiths'
    check(set(u.layers()[0]['events'])==set(u.town.LINES)|{u.town.SHARED},'Wrong smith events')
    smiths=town.verify(folder,control=u.build('town'),image=cart)
    from . import foxglove_smiths_save as s
    saved=s.verify(folder,r.sha(u.build("town")),u.SHA)
    check((folder/'index.html').read_text()==town.gallery(folder),'Changed smith gallery')
    check((F/'repair/long/field.tsv').read_bytes()==(u.parent.FINAL/'repair/long/field.tsv').read_bytes(),
          'Changed Thomas gameplay')
    area=F/'trade'
    choice=trade.verify(area,u.build('trade'),cart)
    page=trade.render(area,root=area)
    if export:
        (area/'index.html').write_text(page)
    check((area/'index.html').read_text()==page,'Different business gallery')
    return dict(source=r.sha(stock),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                trade=choice,saved=saved,smiths=smiths,names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,u.fields(),u.parent.ROOT,2027,7069,358))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=verify(export=args.stage)
    (u.ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Gentian'),sep='\n')
    print(data['trade'],data['smiths'])
