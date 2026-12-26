"""Check live prices plus every retained Cress, Borage and Chicory name fixture."""
import argparse
import json
from . import amaranth as u,flax_stage as shared,cress_check as kitchen
from . import zweig_buyer_check as buyer,zweig_buyer_taps as taps
from .remaster import check

r,F,patch=u.r,u.FINAL,shared.patch


def entries():
    return [dict(events=sorted(u.t.LINES),records=sorted(u.t.ROWS))]


def fixtures():
    c=kitchen.t
    for i,name in c.cases():
        yield 'kitchen/'+str(i)+'/'+name,i,name,None
    tape,tick=c.prior.t.route('yes',0x44b)
    for i,names in c.prior.t.NAMES.items():
        for name in names:
            yield 'guards/'+str(i)+'/'+name,i,name,(tape,[tick],c.prior.t.START)
    for role,name in kitchen.q.assist.cases():
        lo,_,tape,shots=kitchen.q.assist.case(role,True)
        yield 'palace/'+role+'/trial/'+name,None,name,(tape,shots,lo)


def names(folder=F,base=u.parent.SHA,image=u.SHA):
    count=frames=pictures=0
    for tail,actor,name,args in fixtures():
        pair=[]
        paths=[]
        for side,sha in (('base',base),('trial',image)):
            root=folder/'names'/side/tail
            paths.append(root)
            pair.append(buyer.field.kc.read(root,sha,*args)if args else
                        kitchen.evidence(root,sha,'yes',actor,name,False))
        if not args:
            kitchen.gameplay(*pair,'yes')
            kitchen.pictures(*paths,'yes',actor,name)
        check(all(x[:13]+x[14:]==y[:13]+y[14:]for x,y in zip(*pair)),'Changed name route '+tail)
        shots=list(paths[0].glob('*.png'))
        check(all(p.read_bytes()==(paths[1]/p.name).read_bytes()for p in shots),'Changed picture '+tail)
        frames+=len(pair[0])
        count+=1
        pictures+=len(shots)
    check(count==93 and pictures==386,'Missing name checks')
    return dict(pairs=count,frames=frames,pictures=pictures)


def checks(cart):
    profiles=u.fields()
    check(sorted(profiles[-1]['events'])==entries()[0]['events'],'Wrong script IDs')
    return dict(names=shared.taftan_square_probe.verify_extra(F/'guards',cart),
                **shared.aster_stage.controls(cart,F,u.SHA,u.parent.ROOT),
                **shared.field_checks(F,cart,u.SHA,profiles,u.parent.ROOT,2027,6573,316))


def verify():
    cart=u.read()
    check(cart==u.build()and u.parent.read()==u.parent.build(),'Unexpected Amaranth parent')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Amaranth IPS')
    path=F/'buyer'
    return dict(source=r.sha(source),parent=u.parent.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                buyer=buyer.verify(path,control=u.parent.read(),image=cart),
                taps=taps.verify(path,u.parent.SHA,u.SHA),earlier=names(),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Amaranth'),sep='\n')
    print(result['buyer'],result['earlier'])
