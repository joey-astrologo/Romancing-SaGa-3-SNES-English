"""Verify the Faros conversations and the two live sword commands."""
import argparse
import json
from . import purslane as u,flax_stage as shared,campanula_palace as combat,foxglove_faros_check as town
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.town.LINES),records=sorted(u.town.PAGES))]


def thomas_check(previous):
    check(previous==dict(frames=137415,other_ram=2137),'Unexpected Thomas reference')
    traces=combat.old.fields(combat.old.pair(F/'battle','cold'),0,combat.u.WINDOWS)
    for layer,cold in zip((u.parent,u),traces):
        rows=(layer.FINAL/'repair/long/field.tsv').read_bytes().splitlines()
        check(len(rows)==137415 and len(cold)==169771 and rows==cold[:len(rows)],
              'Thomas diverged from the sword menu route')
    changed=sum(n for _,n in combat.u.WINDOWS)
    check(changed==529,'Unexpected sword intervals')
    # The cumulative test counts differences from Cumin. Earlier commands
    # already changed 475 of the 529 samples on the sword list.
    raw=(u.cumin.ROOT/'home/thomas/field.tsv').read_bytes()
    check(r.sha(raw)==u.cumin.TRACE,'Changed Cumin reference')
    reference=raw.splitlines()
    old,new=[{i for i,(x,y)in enumerate(zip(reference,cold))if x!=y}for cold in traces]
    windows={tick+j for tick,n in combat.u.WINDOWS for j in range(n)}
    check(len(old)==2137 and len(old & windows)==475 and new==old|windows,'Wrong shared menu frames')
    return dict(frames=137415,other_ram=len(new))


def checks(cart):
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT,thomas_check=thomas_check),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,7069,335))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Purslane parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Purslane IPS')
    root=F/'battle'
    battle=combat.verify(root,u.build('battle'),cart)
    check(json.loads((root/'results.json').read_text())==json.loads(json.dumps(battle))and
          (root/'index.html').read_text()==combat.render(root,battle),'Changed sword evidence')
    path=F/'faros'
    area=town.verify(path,control=u.build(0x711),image=cart)
    check((path/'index.html').read_text()==town.gallery(path),'Changed Faros gallery')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                battle=battle,town=area,**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Purslane'),sep='\n')
    print(result['town'],result['battle']['journey'])
