"""Verify the rescue, the tournament and the cumulative Violet image."""
import argparse
import json
from . import violet as u,flax_stage as shared,larkspur_rescue_check as rescue,zweig_gate_check as gate
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=[0x5cf,0x5d2],records=sorted(u.gate.LINES[0x5cf]+u.gate.LINES[0x5d2])),
            dict(events=sorted(u.rescue.JOBS),records=sorted(u.rescue.LINES))]


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-2:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,5443,296))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Violet parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Violet IPS')
    path=F/'gate'
    check((path/'index.html').read_text()==gate.gallery(path),'Changed gate gallery')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                gate=gate.verify(path,control=u.build(0x5cf),image=cart),
                rescue=rescue.joined(F/'rescue',cart,u.SHA),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Violet'),sep='\n')
    print(result['rescue'],result['gate'])
