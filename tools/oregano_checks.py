"""Verify the combined Oregano evidence, including the previous controller inputs."""
import json
from . import oregano as o, marjoram_checks as base, oregano_town, story_map, sycamore
from .remaster import check

root=o.FINAL
r=o.r


def tracker():
    return story_map.write(root,root/'extra',o.SHA,'Oregano',throne=True,audience='oregano',palace=root/'palace')


def safety():
    return sycamore.safety(root/'safety',o.read(),audience='oregano')


def bedroom():
    proof=base.bedroom()
    for key in proof['cases']:
        a,b=[folder/'bedroom'/key for folder in (o.parent.FINAL,root)]
        check((b/'sha256.txt').read_text().strip()==o.SHA,'Wrong bedroom recording')
        names={p.name for p in a.iterdir() if p.suffix in ('.png','.json','.tsv')}
        check(names=={p.name for p in b.iterdir()if p.suffix in ('.png','.json','.tsv')},'Different bedroom files')
        if key=='normal/katarina':
            # Unchanged inputs now reach the cell 89 ticks later. Follow the
            # independent fast-input replay for those two later screenshots.
            paired=o.palace.ROOT/'unchanged/katarina'
            check((paired/'sha256.txt').read_text().strip()==o.SHA,'Wrong fixed-input recording')
            for name in ('field.tsv','t11000.png','t11170.png'):
                check((b/name).read_bytes()==(paired/name).read_bytes(),'Incorrect later frame')
                names.remove(name)
            before,after=[json.loads((folder/'core.json').read_text()) for folder in (a,b)]
            for t in ('11000','11170'):
                check(after['state'][t]==json.loads((paired/'core.json').read_text())['state'][t],
                      'Incorrect jail state')
                before['state'][t]=after['state'][t]
            check(before==after,'Changed bedroom states')
            names.remove('core.json')
        for name in names:
            check((a/name).read_bytes()==(b/name).read_bytes(),'Changed bedroom capture '+key+' '+name)
    return dict(proof,sha256=o.SHA)


def verify(*,gallery=False):
    check(o.read()==o.palace.overlay()[1],'Wrong confrontation overlay')
    result=dict(sha256=o.SHA,palace=o.palace.verify(),town=oregano_town.verify(),bedroom=bedroom(),
                sources=tracker(),routing=base.probes(build=o),safety=safety(),
                exits=base.prior.prev.exits_on(root,o.SHA,'oregano'),
                sarah=base.prior.old.previous.sarah(root/'keyboard/camp',o.SHA))
    for name in ('journey','formation','guest','wallet','menus','batteries','names'):
        result['keyboard' if name=='names' else name]=getattr(base,name)(build=o)
    result.update(base.spells(build=o,gallery=gallery,title='Oregano'),**base.routes(build=o))
    if gallery:
        o.palace.scene.gallery(o.palace.ROOT,label='Marjoram')
    return result
