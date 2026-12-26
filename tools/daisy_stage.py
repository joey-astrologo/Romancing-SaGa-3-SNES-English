"""Verify the audiences, the expanded chest receipts and the cumulative Daisy image."""
import argparse
import json
from . import daisy as u,flax_stage as shared,larkspur_return_check as palace,foxglove_rewards_check as chests
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=[0x56b,0x56c],records=sorted(set(u.rewards.LINES[0x56b]+u.rewards.LINES[0x56c])-{67844})),
            dict(events=sorted(u.palace.JOBS),records=sorted(u.palace.LINES))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-2:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,6002,299))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Daisy parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Daisy IPS')
    path=F/'chests'
    check((path/'index.html').read_text()==chests.gallery(path),'Changed chests gallery')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                chests=chests.verify(path,control=u.build(0x56b),image=cart),
                palace=palace.joined(F/'palace',cart,u.SHA),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Daisy'),sep='\n')
    print(result['palace'],result['chests'])
