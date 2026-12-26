"""Verify four field layers on the same Delphinium image and rebuild its private IPS."""
import argparse
import json
from . import delphinium as u, flax_stage as shared, hyacinth_check as town
from . import larkspur_lance_check as lance, larkspur_cross_check as cross, foxglove_pub_check as pub
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.lance.SCRIPTS),records=sorted(u.lance.PAGES)),
            dict(events=sorted(u.cross.JOBS),records=sorted(u.cross.PAGES)),
            dict(events=sorted(u.pub.LINES),records=sorted(u.pub.LAYOUT)),
            dict(events=sorted(u.town.LINES),records=sorted(u.town.LINES.values()))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-4:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,3515,255))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build()[-1],'Unexpected Delphinium parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Delphinium IPS')
    for name,mod in [('pub',pub),('yarmouth',town)]:
        path=F/name
        check((path/'index.html').read_text()==mod.gallery(path),'Changed gallery '+name)
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                town=town.verify(F/'yarmouth',control=u.build(0x624),image=cart),
                pub=pub.verify(F/'pub',control=u.build(0x500),image=cart),
                lance=lance.joined(F/'lance',cart,u.SHA),cross=cross.joined(F/'cross',cart,u.SHA),
                **checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Delphinium'),sep='\n')
    print(result['town'],result['lance'],result['cross'],result['pub'])
