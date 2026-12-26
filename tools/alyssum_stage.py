"""Validate all three field layers against their controls and the Calendula save tests."""
import argparse
import json
from . import alyssum as u, flax_stage as shared, lupine_check as town
from . import larkspur_pub_check as pub, foxglove_firm_check as firm
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(table),records=sorted(k for seq in table.values()for k in seq))
            for table in (u.pub.LINES,{n:[x[0]for x in items]for n,items in u.firm.LINES.items()},u.town.LINES)]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-3:]]==[d['events']for d in entries()],'Changed field set')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,2476,237))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build()[-1],'Unexpected Alyssum parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Alyssum IPS')
    for name,mod in [('firm',firm),('seahawk',town)]:
        path=F/name
        check((path/'index.html').read_text()==mod.gallery(path),'Changed gallery '+name)
    town.supplement()
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                town=town.verify(F/'seahawk',control=u.build(0x61f),image=cart),
                loanne=pub.joined(F/'loanne',cart,u.SHA),
                firm=firm.verify(F/'firm',control=u.build(0x542),image=cart),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Alyssum'),sep='\n')
    print(result['town'],result['loanne'],result['firm'])
