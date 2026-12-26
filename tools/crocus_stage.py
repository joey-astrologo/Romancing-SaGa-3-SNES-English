"""Verify the native Pidona call chain, glyph maps, compatibility and patch."""
import argparse
import json
from . import crocus as c, jonquil_stage as prior, pidona_watch_check as watch
from .remaster import check

r,j,root,folder,patch=c.r,c.j,c.ROOT,c.FINAL,prior.patch


def entries():
    return [dict(events=[0x560,0x561],records=[n for n in c.w.g.SOURCES if n!=67393])]


def controls(cart):
    fields=c.fields()
    marks=j.s.v.prev.verify_markers(cart,fields)
    check(len(marks)==4604 and len(fields[-1]['marks'])==297,'Wrong 4D map')
    previous=json.loads((j.ROOT/'verified.json').read_text())
    checks=j.s.v.repair.verify(folder/'repair',cart,c.SHA,marks)
    check(checks==dict(previous['repair'],sha256=c.SHA),'Changed Thomas or custom names')
    routes=j.s.v.prev.prev.routes.verify(folder/'routes',cart)
    check(routes==previous['controls'],'Changed earlier controls')
    for path in [folder/'repair/probe',c.w.ROOT/'bank']:
        check((folder/'bank/routes.bin').read_bytes()==(path/'routes.bin').read_bytes(),
              'Different marker sweeps')
    return dict(controls=routes,repair=checks,outpost=j.fight.verify(folder/'outpost',cart))


def verify():
    cart=c.read()
    check(cart==c.build() and j.read()==j.build()[-1],'Changed Crocus or Jonquil')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,c.SHA)
    check(r.sha(encoded)==c.IPS and patch.apply(source,encoded)==cart,'Wrong Crocus patch')
    info=watch.verify()
    probes=watch.probes()
    check(info['pairs']==6 and probes==dict(selectors=3072,cursors=74184,marks=4604),'Missing Pidona tests')
    return dict(source=r.sha(source),parent=j.SHA,sha256=c.SHA,patch=c.IPS,fields=entries(),
                watch=info,probes=probes,**controls(cart),safety=c.safety())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    result=verify()
    (root/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if parser.parse_args().stage:
        print(*patch.export(r.rom_bytes(),c.read(),c.SHA,'Crocus'),sep='\n')
    print(result['watch'])
