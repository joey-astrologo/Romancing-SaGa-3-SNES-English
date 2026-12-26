"""Validate the guarded bedroom prompts."""
import argparse
import json
from . import heather as b, crocus_stage as prior
from . import hibiscus_shadow_check as room, hibiscus_gates_check as throne
from .remaster import check

r,c,j,root,folder,patch=b.r,b.c,b.j,b.ROOT,b.FINAL,prior.patch
LAYERS=dict(room=room.m.SHA)


def entries():
    return [dict(events=list(range(0x452,0x457)),records=list(room.m.RECORDS))]


def trials(cart):
    check(b.build()==cart,'Wrong bedroom trial')
    study=room.verify()
    doors=room.joined(folder/'shadow',cart,b.SHA)
    guard=room.cpu.verify(folder/'shadow/guard',cart)
    check(doors['visits']==12 and study['markers']==242 and guard['total']==4713,'Changed doors')
    return dict(room=doors,guard=guard)


def controls(cart):
    fields=b.fields()
    marks=j.s.v.prev.verify_markers(cart,fields)
    check(len(marks)==4846 and len(fields[-1]['marks'])==242,'Wrong new glyphs')
    previous=json.loads((c.ROOT/'verified.json').read_text())
    checks=j.s.v.repair.verify(folder/'repair',cart,b.SHA,marks)
    check(checks==dict(previous['repair'],sha256=b.SHA),'Changed Thomas or custom names')
    routes=j.s.v.prev.prev.routes.verify(folder/'routes',cart)
    check(routes==previous['controls'],'Changed earlier controls')
    check((folder/'bank/routes.bin').read_bytes()==(folder/'repair/probe/routes.bin').read_bytes(),
          'Different marker sweeps')
    gov=throne.joined(folder/'government',cart,b.SHA,development=False,bedroom=True)
    check(gov['visits']==91,'Missing earlier visits')
    return dict(controls=routes,repair=checks,outpost=j.fight.verify(folder/'outpost',cart),government=gov)


def verify():
    cart=b.read()
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,b.SHA)
    check(r.sha(encoded)==b.IPS and patch.apply(source,encoded)==cart,'Wrong Heather patch')
    return dict(source=r.sha(source),parent=c.SHA,sha256=b.SHA,patch=b.IPS,layers=LAYERS,fields=entries(),
                **trials(cart),**controls(cart),safety=b.safety())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    result=verify()
    (root/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if parser.parse_args().stage:
        print(*patch.export(r.rom_bytes(),b.read(),b.SHA,'Heather'),sep='\n')
    print(result['room'])
