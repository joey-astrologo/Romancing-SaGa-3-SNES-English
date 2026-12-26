"""Verify bank 75 and the Pidona replay package before generating the private image."""
import argparse
import json
from . import flax as u, flax_check, firefly_check, foxglove_town_check, foxglove_craft_check
from . import lavatera_stage as prior, aster_stage, taftan_square_probe
from .remaster import check

a,p,r,F,patch=u.a,u.p,u.r,u.FINAL,prior.patch


def entries():
    return [dict(events=sorted(u.town.LINES),records=sorted(u.town.LINES.values())),
            dict(events=[0x54e],records=sorted([*u.f.SPEECH,66254,66256,66259,66261])),
            dict(events=sorted(u.craft.SCRIPTS),records=sorted(k for rows in u.craft.SCRIPTS.values()for k in rows))]


def checks(cart):
    profiles=u.fields()
    parts=profiles[-3:]
    check(all(sorted(layer['events'])==entry['events']for layer,entry in zip(parts,entries())),'Wrong events')
    return field_checks(F,cart,u.SHA,profiles,u.l.ROOT,2027,1198,215)


def field_checks(folder,cart,digest,profiles,parent,lower_count,upper_count,added):
    """Sweep all field banks and compare the save matrix with the accepted parent."""
    check(r.sha(cart)==digest,'Wrong field image')
    expanded={x for layer in profiles for x in layer['marks'] if x>>16 in (0x73,0x75)}
    pool=[x for layer in profiles for x in layer['marks'] if x>>16==0x73]
    if pool:
        from . import acacia_pool
        acacia_pool.p.check_reader(cart)
    else:
        a.p.check_reader(cart)
    first=p.a.s.event(p.a.s.parent())
    lower=[x for layer in profiles for x in layer['marks']if x>>16==0x4f]
    check(len(set(lower))==len(lower)==lower_count and set(first['marks'])<=set(lower),'Wrong 4F mark count')
    reader=p.a.primula_probe.verify(folder,cart,first,extra=sorted(set(lower)-set(first['marks'])),expanded=expanded)
    bitmap=dict(a.p.edits(a.p.j.read(),lower))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap,'Wrong 4F map')
    upper=[x for layer in profiles for x in layer['marks']if x>>16==0x75]
    check(len(upper)==upper_count,'Wrong 75 mark count')
    for pc,data in u.c.edits(u.n.read(),upper):
        if pool and pc==u.c.CODE:
            index=acacia_pool.p.BRANCH-pc
            data=data[:index]+dict(acacia_pool.p.reader(acacia_pool.p.b.read()))[acacia_pool.p.BRANCH]+data[index+1:]
        check(cart[pc:pc+len(data)]==data,'Changed reader or glyph map')
    old=p.h.j.s.v.prev.prev
    matrix=old.p.l.iris.check_matrix(folder,cart,digest,profiles,kitchen=True)
    matrix['high_edges']=old.qc.run.k.check_edges(folder/'edges',cart)
    previous=json.loads((parent/'verified.json').read_text())['safety']
    check(matrix==dict(previous,routing=dict(previous['routing'],sha256=digest,added=added,probes=670213+(65536 if pool else 0))),
          'Changed compatibility results')
    p.h.c.verify_edges(folder,profiles)
    if pool:
        reader['pool']=acacia_pool.validate(folder,cart,pool,upper)
    return dict(reader=reader,safety=matrix)


def verify():
    cart=u.read()
    check(cart==u.build()and u.l.read()==u.l.build()[-1],'Wrong Flax parent or image')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,u.SHA)
    check(r.sha(encoded)==u.IPS and patch.apply(source,encoded)==cart,'Wrong Flax IPS')
    base=u.l.read()
    return dict(source=r.sha(source),parent=u.l.SHA,sha256=u.SHA,patch=u.IPS,fields=entries(),
                visitors=flax_check.branches(),cold=flax_check.cold(),
                thomas=firefly_check.verify(F/'thomas',base,cart),
                town=foxglove_town_check.verify(F/'town',control=base,image=cart),
                craft=foxglove_craft_check.verify(F/'workshop',control=base,image=cart),
                names=taftan_square_probe.verify_extra(F/'guards',cart),
                **aster_stage.controls(cart,F,u.SHA,u.l.ROOT),**checks(cart))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (u.ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),u.read(),u.SHA,'Flax'),sep='\n')
    print(result['thomas'],result['town'],result['craft'],result['cold'])
