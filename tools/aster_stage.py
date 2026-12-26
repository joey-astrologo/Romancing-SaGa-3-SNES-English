"""Field-bank and choice checks for Sarah’s conversation with Ellen."""
import argparse
import json
from . import aster as a, heather_stage as prior, crocus_sisters_check as sisters
from .remaster import check

r,h,root,folder,patch=a.r,a.h,a.ROOT,a.FINAL,prior.patch


def entries():
    return [dict(events=[0x47c,0x47e],records=list(a.s.SOURCES))]


def checks(cart):
    a.p.check_reader(cart)
    info=a.s.event(a.s.parent())
    marks=info['marks']
    check(len(marks)==144 and list(info['events'])==entries()[0]['events'],'Unexpected sisters scope')
    bitmap=dict(a.p.edits(a.p.j.read(),marks))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap,'Wrong 4F glyph positions')
    cpu=a.primula_probe.verify(folder,cart,info)
    previous=h.study.cpu.verify(folder/'guard',cart)
    check(previous['total']==4713 and cpu==dict(branches=276,bank=74184),'Wrong CPU gate')
    record=sisters.verify(folder/'sisters',control=h.read(),image=cart)
    check((folder/'sisters/index.html').read_text()==sisters.gallery(folder/'sisters'),'Changed name comparison')
    return dict(dispatch=previous,reader=cpu,sisters=record,walk=a.walk())


def controls(cart,folder=folder,sha=a.SHA,parent=h.ROOT,*,thomas_check=None):
    j=h.j
    previous=json.loads((parent/'verified.json').read_text())
    earlier=h.fields()
    marks=j.s.v.prev.verify_markers(cart,earlier)
    checks=j.s.v.repair.verify(folder/'repair',cart,sha,marks)
    if thomas_check is not None:
        previous['repair']['thomas']=thomas_check(previous['repair']['thomas'])
    check(checks==dict(previous['repair'],sha256=sha),'Changed Thomas or custom names')
    routes=j.s.v.prev.prev.routes.verify(folder/'routes',cart)
    check(routes==previous['controls'],'Changed palace or workshop')
    check((folder/'bank/routes.bin').read_bytes()==(folder/'repair/probe/routes.bin').read_bytes(),
          'Different 4D marker sweeps')
    doors=h.study.joined(folder/'shadow',cart,sha,sarah=True)
    check(doors==previous['room'],'Changed bedroom')
    return dict(controls=routes,repair=checks,outpost=j.fight.verify(folder/'outpost',cart),room=doors)


def verify():
    cart=a.read()
    check(cart==a.build(),'Changed Aster')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,a.SHA)
    check(r.sha(encoded)==a.IPS and patch.apply(source,encoded)==cart,'Wrong Aster patch')
    return dict(source=r.sha(source),parent=h.SHA,sha256=a.SHA,patch=a.IPS,fields=entries(),
                **checks(cart),**controls(cart),safety=a.safety())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    result=verify()
    (root/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if parser.parse_args().stage:
        print(*patch.export(r.rom_bytes(),a.read(),a.SHA,'Aster'),sep='\n')
    print(result['sisters'])
