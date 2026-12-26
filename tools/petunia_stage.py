"""Verify the complete Petunia image, both layers and their independent controls."""
import argparse
import json
from . import petunia as p, aster_stage as prior, aster_sinon_check as sinon
from .remaster import check

r,a,h,root,folder,patch=p.r,p.a,p.h,p.ROOT,p.FINAL,prior.patch


def entries():
    return [dict(events=[0x47b],records=[49652,49664])]


def checks(cart,control):
    a.p.check_reader(cart)
    earlier=a.s.event(a.s.parent())
    extra=p.s.event(a.read())
    marks=earlier['marks']+extra['marks']
    check(len(marks)==159 and list(extra['events'])==entries()[0]['events'],'Unexpected field scope')
    bitmap=dict(a.p.edits(a.p.j.read(),marks))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap,'Wrong 4F glyph positions')
    cpu=a.primula_probe.verify(folder,cart,earlier,extra=extra['marks'])
    guards=h.study.cpu.verify(folder/'guard',cart)
    check(guards['total']==4713 and cpu==dict(branches=276,bank=74184),'Wrong CPU gate')
    result=sinon.verify(folder/'sinon',cart)
    check(result==sinon.verify(),'Changed dialogue in combined build')
    for path in (folder/'sinon',p.s.FINAL):
        check((path/'index.html').read_text()==sinon.gallery(path),'Stale dialogue gallery')
    battle=folder/'battle'
    data=p.g.verify(battle,control,cart)
    check(json.loads((battle/'results.json').read_text())==data and
          (battle/'index.html').read_text()==p.g.gallery(battle),'Changed Yarmouth evidence')
    return dict(dispatch=guards,reader=cpu,sinon=result,battle=data)


def verify():
    cart=p.read()
    control,battle,image=p.build()
    check(cart==image and (folder/'control.sfc').read_bytes()==control and
          (folder/'battle-only.sfc').read_bytes()==battle,'Changed Petunia')
    source=r.rom_bytes()
    encoded=patch.encode(source,cart,p.SHA)
    check(r.sha(encoded)==p.IPS and patch.apply(source,encoded)==cart,'Wrong Petunia patch')
    return dict(source=r.sha(source),parent=a.SHA,sha256=p.SHA,patch=p.IPS,fields=entries(),
                **checks(cart,control),**prior.controls(cart,folder,p.SHA,a.ROOT),safety=p.safety())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (root/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),p.read(),p.SHA,'Petunia'),sep='\n')
    print(result['sinon'])
