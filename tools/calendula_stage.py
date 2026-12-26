"""Verify both orderings of the workshop and battle changes before staging."""
import argparse
import json
from . import calendula as u, flax_stage as prior, foxglove_orders_check as orders, daphne_check as battle
from .remaster import check

F,r,f,patch=u.FINAL,u.r,u.f,prior.patch


def entries():
    return [dict(events=sorted(u.o.SCRIPTS),records=sorted(u.o.WORDS))]


def checks(cart):
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Assignments missing')
    return dict(names=prior.taftan_square_probe.verify_extra(F/'guards',cart),
                **prior.aster_stage.controls(cart,F,u.SHA,f.ROOT),
                **prior.field_checks(F,cart,u.SHA,profiles,f.ROOT,2027,1278,219))


PINS=('a310b20b3edb60ecdba3dfea50e292bfbf1ed9f8d69e791c315fc7dc53aabfee',
      'e82672b5c80d0e1255076440722b31eb5379a8349c9ba8332e2de86e7ad03cb4')


def verify():
    interim,cart=u.build()
    check(cart==u.read()and f.read()==f.build()and r.sha(interim)==orders.u.SHA,'Unrecognized Calendula parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Calendula IPS')
    check((F/'orders/index.html').read_text()==orders.gallery(F/'orders')and
          (F/'battle/index.html').read_text()==battle.gallery(F/'battle',compact=True),'Changed gallery')
    control=u.d.compact(f.read())
    check(r.sha(control)==battle.FINAL_SHA,'Changed battle layer')
    result=battle.verify(F/'battle',interim,cart,*f.cold_inputs(),pins=PINS,compact=True)
    # Workshop code is not executed on the rescue route.
    ref=f.FINAL/'return'
    actual=F/'battle/base/cold'
    for name in ['field.tsv',*[f't{t}.png'for t in (*f.cold_inputs()[1],169771)]]:
        check((ref/name).read_bytes()==(actual/name).read_bytes(),'Unexpected assignment effect '+name)
    return dict(source=r.sha(source),parent=f.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                orders=orders.verify(F/'orders',control=control,image=cart),battle=result,**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Calendula'),sep='\n')
    print(result['orders'],result['battle']['route'])
