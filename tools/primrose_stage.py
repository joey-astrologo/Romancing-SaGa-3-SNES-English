"""Gate the private Primrose ROM and IPS on cartridge and route evidence."""
import argparse
import json
from . import primrose as p, pidona_workshop_check as shop, hibiscus_help_check as help_check
from . import expanded_patch as patch, narcissus_check as battle
from .remaster import check

r,root=p.r,p.ROOT
PATCH='f7938808fdb39e5efb7b0c752e810d79824a89ddd161e7c2184ec4f05e3ed136'


def focused():
    cart=p.read()
    check(p.build()==cart,'Primrose layers changed')
    routes=p.compare()
    workshop=shop.verify()
    check(shop.joined(p.FINAL/'workshop',cart)==(12,97) and workshop['records']==29 and
          workshop['marks']==986 and workshop['frames']==141360,'Incomplete workshop')
    menu=help_check.joined()
    check(menu==dict(sha256=p.SHA,assisted=22,frames=38760,screens=116,
                     records=[55516,55530,55547]),'Incomplete Help')
    combat=battle.verify(p.FINAL/'battle',p.encounter_parent())
    check(combat==json.loads((p.FINAL/'battle/results.json').read_text()) and
          combat['trial']==p.SHA and combat['frames']==16854 and combat['visible']==2095,
          'Changed command restores')
    return dict(routes=routes,workshop=workshop,menu=menu,battle=combat)


def verify():
    data=focused()
    base,image=r.rom_bytes(),p.read()
    encoded=patch.encode(base,image,p.SHA)
    check(r.sha(encoded)==PATCH and patch.apply(base,encoded)==image,'Wrong Primrose IPS')
    return dict(source=r.sha(base),parent=p.PARENT,sha256=p.SHA,patch=PATCH,layers=p.LAYERS,
                fields=[dict(records=list(p.w.w.SOURCES),events=list(p.w.w.NATIVE)),
                        dict(records=list(p.h.RECORDS.values()),events=list(p.h.NATIVE))],
                safety=p.safety(),**data)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=verify()
    (root/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),p.read(),p.SHA,'Primrose'),sep='\n')
    print(report['routes'],report['safety']['saves'])
