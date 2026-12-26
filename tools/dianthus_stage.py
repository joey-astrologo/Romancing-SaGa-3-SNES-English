"""Verify the forest replacement, two Muse scenes and the early and late battle labels."""
import argparse
import json
from . import dianthus as u, flax_stage as shared, brunnera_check as combat
from . import larkspur_forest_check as forest, foxglove_muse_check as muse
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=[0x49f,0x4a1],records=sorted(u.forest.PAGES)),
            dict(events=sorted(u.muse.LINES),records=sorted(u.muse.PAGES))]


def thomas_check(previous):
    check(previous==dict(frames=137415,other_ram=1537),'Unexpected Thomas reference')
    runs=[]
    for layer,side in ((u.parent,'control'),(u,'trial')):
        rows=(layer.FINAL/'repair/long/field.tsv').read_bytes().splitlines()
        cold=(F/'battle'/side/'cold/field.tsv').read_bytes().splitlines()
        check(len(rows)==137415 and rows==cold[:len(rows)],'Thomas diverged from the cold battle replay')
        runs.append(rows)
    check(combat.fields(*runs)==600,'Wrong Goblin intervals')
    return dict(frames=137415,other_ram=2137)


def checks(cart):
    profiles=u.fields()
    check([sorted(p['events'])for p in profiles[-2:]]==[d['events']for d in entries()],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT,thomas_check=thomas_check),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,4394,276))


def verify():
    before,cart=u.build()
    check(cart==u.read()and u.parent.read()==u.parent.build(),'Wrong Dianthus parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Dianthus IPS')
    for name,mod in [('muse',muse),('battle',combat)]:
        path=F/name
        check((path/'index.html').read_text()==mod.gallery(path),'Changed gallery '+name)
    battle=combat.verify(F/'battle',before,cart,*u.f.cold_inputs())
    check(json.loads((F/'battle/results.json').read_text())==json.loads(json.dumps(battle)),'Changed battle report')
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                battle=battle,forest=forest.joined(F/'forest-complete',cart,u.SHA),
                muse=muse.verify(F/'muse',control=u.build(0x569)[1],image=cart),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Dianthus'),sep='\n')
    print(result['forest'],result['muse'],result['battle']['field'])
