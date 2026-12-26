"""Verify Ryblov and the buyer without the experimental sword overlay."""
import argparse
import json
from . import acacia as u,flax_stage as shared,amaranth_stage as prices
from . import foxglove_ryblov_check as town,foxglove_family_check as family
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(m.LINES),records=sorted(table))for m,table in
            ((u.town,u.town.PAGES),(u.family,u.family.PAGES),(u.t,u.t.ROWS))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-3:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,6744,320))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Acacia parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Acacia IPS')
    base=u.parent.read()
    for addr,raw in u.family.parent.combat.edits(base):
        check(cart[addr:addr+len(raw)]==base[addr:addr+len(raw)],'Unreleased sword code')
    proof={}
    for name,mod,event in [('town',town,0x6fb),('family',family,0x709)]:
        area=F/name
        proof[name]=mod.verify(area,control=u.build(event),image=cart)
        check((area/'index.html').read_text()==mod.gallery(area),'Changed gallery '+name)
    path=F/'buyer'
    control=u.build(0x5a6)
    digest=r.sha(control)
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                buyer=prices.buyer.verify(path,control=control,image=cart),
                taps=prices.taps.verify(path,digest,u.SHA),earlier=prices.names(F,digest,u.SHA),
                **proof,**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Acacia'),sep='\n')
    print(result['buyer'],result['earlier'],result['town'],result['family'])
