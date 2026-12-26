"""Check both solo warnings and the Faros landings."""
import argparse
import json
from . import chamomile as u,flax_stage as shared,larkspur_shipwreck_check as shore,larkspur_warning_check as stairs
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(m.BOUNDS),records=sorted(m.LINES))for m in (u.shore,u.stairs)]


def edited():
    frames=0
    for lead in stairs.u.LEADS:
        folder=F/'edited'/lead
        ref=u.stairs.FINAL/'luna/trial'/lead
        lines=stairs.visit(folder,lead,u.SHA,name='Luna')
        check(lines==stairs.visit(ref,lead,u.stairs.SHA,name='Luna'),'Changed edited-name warning')
        frames+=len(lines)
        keys,shots=stairs.u.plan(lead)
        for tick in [*shots,len(keys)]:
            name=f't{tick}.png'
            check((folder/name).read_bytes()==(ref/name).read_bytes()==(F/'stairs'/lead/name).read_bytes(),
                  'Wrong passenger after naming')
    return frames


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Different Chamomile parent')
    stock=r.rom_bytes()
    encoded=patch.encode(stock,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(stock,encoded)==cart,'Different Chamomile IPS')
    check((F/'repair/long/field.tsv').read_bytes()==(u.parent.FINAL/'repair/long/field.tsv').read_bytes(),
          'Changed Thomas gameplay')
    profiles=u.fields()
    check([sorted(part['events'])for part in profiles[-2:]]==[k['events']for k in entries()],'Wrong scripts')
    return dict(source=r.sha(stock),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                shore=shore.joined(F/'shore',cart,u.SHA),stairs=stairs.joined(F/'stairs',cart,u.SHA),
                originals=[shore.verify(),stairs.verify()],edited=edited(),
                names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,7069,391))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Chamomile'),sep='\n')
    print(data['shore'],data['stairs'],data['edited'])
