"""Verify the private Rosehip cartridge against the paired recordings before export."""
import argparse
import json
from . import rosehip as t, expanded_patch as patch, hibiscus_advisors_join as menu
from .remaster import check

r,root=t.r,t.ROOT
PATCH='7aa8aa3d957f8405ad4da830f13d32be7403adfcafc3e32b5826216eb5beb4a3'
ORDER='b65b7f79695837f9d88a29510a21e4d435020130cc31b5a2b59f6dc465dde523'
LAYERS=dict(order=ORDER,advisors=t.advisors.SHA,commands=t.COMMANDS,reader=t.qc.run.SHA)


def entries():
    return [dict(records=t.advisors.RECORDS,events=list(t.advisors.NATIVE)),
            dict(records=list(t.order.SOURCES),events=[i for group in t.order.GROUPS.values()for i in group])]


def focused():
    cart=t.read()
    control,image=t.build()
    check(cart==image and r.sha(t.order.build(t.order.parent()))==ORDER,'Changed candidate')
    reader=t.qc.verify()
    check(reader['empty']==LAYERS['reader'] and reader['cold']==87180,'Missing reader controls')
    data=menu.verify(t.FINAL,cart,t.SHA)
    check(data==dict(sha256=t.SHA,assisted=13,frames=24600,screens=79,records=t.advisors.RECORDS,
                     help=dict(routes=22,frames=38760,screens=116)),'Incomplete government evidence')
    old=t.routes.verify(t.FINAL/'routes',cart)
    check(old==dict(palace_pairs=10,workshop=12,panels=97),'Changed earlier battle or workshop')
    battle=t.fight.verify(t.FINAL/'battle',control)
    check(battle==json.loads((t.FINAL/'battle/results.json').read_text()) and
          battle['trial']==t.SHA and battle['cold']==54350 and
          sum(v['frames']for v in battle['groups'].values())==8005,'Incomplete combat evidence')
    return dict(controls=old,battle=battle,menu=data,reader=reader)


def verify():
    from . import pidona_order_check as dialogue
    source=r.rom_bytes()
    image=t.read()
    encoded=patch.encode(source,image,t.SHA)
    check(r.sha(encoded)==PATCH and patch.apply(source,encoded)==image,'Wrong Rosehip IPS')
    checks=focused()
    order=dialogue.joined(t.order.ROOT/'rose',image)
    check(order==dict(routes=28,frames=131206,ink=155,marks=706,image_pairs=247),
          'Incomplete Pidona branches')
    return dict(source=r.sha(source),parent=t.PARENT,sha256=t.SHA,patch=PATCH,layers=LAYERS,
                fields=entries(),safety=t.safety(),order=order,**checks)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=verify()
    (root/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),t.read(),t.SHA,'Rosehip'),sep='\n')
    print(report['order'],report['safety']['saves'])
