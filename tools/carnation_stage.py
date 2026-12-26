"""Check Thomas's meeting with Sarah, the Pidona junction and eight battle announcements."""
import argparse
import json
from . import carnation as u, flax_stage as shared, haworthia_check as combat
from . import larkspur_table_check as table, foxglove_streets_check as streets
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch
PINS=('fe053d18007fd48917dc8232c3ef19443a35d099a4649fa062410a70b56a05e7',
      '71912aa548b804ee4a7043fed48d9f9ad057b556ea3ce44f20c873559a5865bb')


def entries():
    ids=u.table.source(u.f.read())
    return [dict(events=[u.table.ID],records=[i for i in ids if i not in (50081,50085)]),
            dict(events=sorted(u.street.LINES),records=sorted(u.street.LINES.values()))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-2:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,2909,243))


def verify():
    interim,cart=u.build()
    check(cart==u.read()and u.parent.read()==u.parent.build(),'Wrong Carnation parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Carnation IPS')
    check((F/'battle/index.html').read_text()==combat.gallery(F/'battle')
          and (F/'streets/index.html').read_text()==streets.gallery(F/'streets'),'Changed gallery')
    result=combat.verify(F/'battle',interim,cart,pins=PINS)
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                battle=result,table=table.joined(F/'table',cart,u.SHA),
                streets=streets.verify(F/'streets',control=u.control(),image=cart),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Carnation'),sep='\n')
    print(result['table'],result['streets'],result['battle']['battle'])
