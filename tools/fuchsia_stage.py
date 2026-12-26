"""Verify three field layers on the same Fuchsia image and rebuild its private IPS."""
import argparse
import json
from . import fuchsia as u, flax_stage as shared, zweig_streets_check as streets
from . import larkspur_monika_check as monika, foxglove_door_check as door
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.town.LINES),records=sorted(u.town.PAGES)),
            dict(events=sorted(u.door.LINES),records=sorted(u.door.LINES[0x54c])),
            dict(events=sorted(u.monika.JOBS),records=sorted(u.monika.LINES))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-3:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,4724,285))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build()[-1],'Unexpected Fuchsia parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Fuchsia IPS')
    for name,mod in [('streets',streets),('door',door)]:
        path=F/name
        check((path/'index.html').read_text()==mod.gallery(path),'Changed gallery '+name)
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                streets=streets.verify(F/'streets',control=u.build(0x5a1),image=cart),
                door=door.verify(F/'door',control=u.build(0x54c),image=cart),
                monika=monika.joined(F/'monika',cart,u.SHA),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Fuchsia'),sep='\n')
    print(result['streets'],result['monika'],result['door'])
