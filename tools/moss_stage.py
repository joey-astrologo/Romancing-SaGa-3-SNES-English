"""Validate the additional bank, both branches and all earlier field controls."""
import argparse
import json
from collections import Counter
from . import moss as u,flax_stage as shared,larkspur_dark_check as room
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.dark.NATIVE),records=sorted(u.dark.LINES))]


def joined():
    v=room.u
    current=F/'room'
    ref=u.dark.FINAL/'trial'
    frames=shots=snapshots=hashes=changed=0
    offsets=Counter()
    for key in v.ROUTES:
        tape,stops=v.plan(key,True)
        for name in v.NAMES:
            a,b=[p/key/name for p in (ref,current)]
            old,new=[room.visit(p,key,name,sha)for p,sha in ((a,u.dark.SHA),(b,u.SHA))]
            for x,y in zip(old,new):
                if x!=y:
                    check(x[:13]+x[14:]==y[:13]+y[14:],'Changed play or dialogue at '+x[0])
                    hashes+=1
            frames+=len(new)
            for tick in (*stops,len(tape)):
                check((a/f't{tick}.png').read_bytes()==(b/f't{tick}.png').read_bytes(),'Changed dark room screen')
                shots+=1
            for tick,items in room.pages(key).items():
                room.ink(b,tick,key,name,items)
            times={v.START,*stops,len(tape)-1}
            if key=='monika' and name=='stock':
                times.add(v.steps(key)[47692,2]-8)
            for tick in times:
                left,right=[(p/f'w{tick}.bin').read_bytes()for p in (a,b)]
                check(len(left)==len(right)==131072 and r.sha(left)==old[tick-v.START][13]and
                      r.sha(right)==new[tick-v.START][13],'Wrong memory sample')
                check(left[0xef00:]==right[0xef00:]and left[:0x1f64]==right[:0x1f64]and
                      left[0x1f7b:]==right[0x1f7b:],'Different state outside stack')
                offsets.update(i for i in range(0x1f64,0x1f7b)if left[i]!=right[i])
                changed+=left!=right
                snapshots+=1
    check(hashes==56357 and snapshots==651 and changed==251 and
          set(offsets)=={*range(0x1f64,0x1f68),*range(0x1f70,0x1f76),*range(0x1f77,0x1f7b)},
          'Changed stack samples')
    return dict(routes=len(v.ROUTES)*len(v.NAMES),frames=frames,screens=shots,snapshots=snapshots,stack=changed)


def checks(cart):
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,6744,324))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Moss parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Moss IPS')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                room_trials=joined(),**checks(cart),isolated=room.verify())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Moss'),sep='\n')
    print(result['room_trials'],result['reader'])
