"""Recorded evidence on the combined chancellor and Knee Split cartridge."""
from unittest.mock import patch
import json
from . import marjoram as m, fennel_checks as prior, marjoram_route, marjoram_town
from .remaster import check

f,r,root=m.f,m.r,m.FINAL


def monika(folder,*,build=m):
    before=f.FINAL/folder.relative_to(build.FINAL)
    fields=prior.monika(before)
    check((folder/'sha256.txt').read_text().strip()==build.SHA and all(
          (folder/k).read_bytes()==(before/k).read_bytes() for k in fields),'Different Monika recording')
    return fields


def tracker():
    from . import story_map
    return story_map.write(root,root/'extra',m.SHA,'Marjoram',throne=True,audience='marjoram',palace=root/'palace')


def probes(*,build=m):
    from . import throne_promise as probe
    before=probe.x.markers
    base=prior.seq.redwood.h.myules.first.SOURCE.read_bytes()
    info=build.scenes(base)
    def markers(image):
        low=before(image)
        b=f.t.b
        banks=[(b.s.castle.VISIT,b.s.castle.MASK,384),(b.sinon.START,0x5d3210,288),
               (f.d.layout.START,f.d.layout.MASK,f.d.layout.SIZE),
               (f.palace.START,0x67a600,(f.palace.END-f.palace.START)//8)]
        banks.extend(getattr(build,"EXTRA_BITMAPS",()))
        high=[start+i*8+j for start,mask,size in banks for i,v in enumerate(image[mask:mask+size])
              for j in range(8)if v&(1<<j)]
        expected=getattr(build,"LOW_MARKS",3252)
        check(len(low)==expected and len(high)==len(info["bits"])-expected,'Incomplete bitmap')
        return sorted(low+high)
    with patch.object(probe.x,'markers',markers),patch.object(probe,'compile_event',return_value=info):
        return [probe.verify_probes(folder,base,build.read()) for folder in (build.FINAL,build.FINAL/'palace')]


def journey(*,build=m):
    root=build.FINAL
    prior.old.prev.prev.route.recording(root/'route',build.SHA,f.t.SHOTS)
    check(r.sha((root/'route/field.tsv').read_bytes())==f.mastery.TRACE,'Changed Thomas trace')
    for p in (f.FINAL/'route').iterdir():
        if p.suffix in ('.bin','.png','.json','.tsv'):
            check(p.read_bytes()==(root/'route'/p.name).read_bytes(),'Different Thomas sample')
    return dict(prior.journey(),sha256=build.SHA)


def bedroom():
    from . import fennel_route as scene
    proof=prior.bedroom()
    # Recheck every earlier spelling and every image, including both long paths.
    for key in proof['cases']:
        a,b=(v/'bedroom'/key for v in (f.FINAL,root))
        check((b/'sha256.txt').read_text().strip()==m.SHA,'Mixed bedroom trial')
        for shot in a.glob('*.png'):
            check(shot.read_bytes()==(b/shot.name).read_bytes(),'Different bedroom picture '+str(shot))
        for name in ('core.json','schedule.json','field.tsv'):
            left,right=[(v/name).read_bytes()for v in (a,b)]
            if name=='field.tsv'and key=='normal/katarina':
                check(left==(marjoram_route.ROOT/'control/katarina/field.tsv').read_bytes() and
                      right==(marjoram_route.ROOT/'normal/katarina/field.tsv').read_bytes(),'Door replay mismatch')
            else:
                check(left==right,'Changed bedroom '+name)
    return dict(proof,sha256=m.SHA)


def formation(*,build=m):
    root=build.FINAL
    from . import sequoia_formations
    return sequoia_formations.verify(root/'formation',build.read(),compact=True,thyme=True)


def routes(*,build=m):
    root=build.FINAL
    from . import magnolia
    return magnolia.campaign_results(root,build.read(),candidate=build.SHA)


def names(*,build=m):
    root=build.FINAL
    from . import beech
    return beech.camp(root/'keyboard',build.read(),candidate=build.SHA)


def menus(*,build=m):
    root=build.FINAL
    return prior.seq.panels(root,build.read(),candidate=build.SHA)


def safety():
    from . import sycamore
    return sycamore.safety(root/'safety',m.read(),audience='marjoram')


def batteries(*,build=m):
    root=build.FINAL
    from . import saffron_imports
    return saffron_imports.verify(root,build.SHA)


def guest(*,build=m):
    root=build.FINAL
    return prior.old.previous.sage_guest.verify(root/'guest',build.read(),f.d.s.bedroom.event(f.d.s.battle.parent()))


def wallet(*,build=m):
    root=build.FINAL
    from . import fennel_wallet as w
    expected=w.verify()
    q=w.digits
    def same(pair,name):
        if name=='core.json'and pair[1]==root/'saves/load':
            x,y=[json.loads((v/name).read_text())for v in pair]
            entry=x['state']['1450']
            check(entry['event']=='400'and entry['pc']=='FB08B4'and entry['active']==0,'Unexpected corridor')
            entry['pc']='53C2E2'
            check(x==y,'Changed save continuation')
        elif name=='hall.png' and pair[1]==root/'saves/load':
            from . import marjoram_hall as h
            check(all((path/name).read_bytes()==(h.ROOT/'snes9x'/side/name).read_bytes()
                      for path,side in zip(pair,('old','phase'))),'Changed Funds hallway')
        else:
            check((pair[0]/name).read_bytes()==(pair[1]/name).read_bytes(),'Changed Funds '+name)
    with patch.object(q,'expected',w._expected()),patch.object(q,'_same',same):
        stats=prior.prev.funds_on(root,build.read(),build.SHA,beam_check=w._beam)
    check(stats==dict(expected,room_phases=stats['room_phases']),'Different Funds result')
    return stats


def spells(*,gallery=False,build=m,title="Marjoram"):
    root=build.FINAL
    from . import fennel_spells as old
    folder=root/'spells'
    before=old.verify()
    matrix=old.m
    def match(base,new,names):
        previous=old.ROOT/new.relative_to(folder)
        matrix.w.captured(previous,f.SHA)
        matrix.w._match(previous,new,names)
    check(old.prior.lights(folder)==old.prior.lights(old.ROOT) and
          {p.parent.relative_to(folder).as_posix()for p in folder.rglob('sha256.txt')}=={k for k,_ in matrix.jobs()},
          'Changed spell brightness or missing case')
    data=matrix.audit(folder,candidate=build.SHA,match=match)
    check(dict(data,trial=f.SHA,dill_changes=before['dill_changes'])==before,'Changed spell timing')
    if gallery:
        matrix.render(folder,data)
        p=folder/'index.html'
        p.write_text(p.read_text().replace('Chestnut',title).replace('CHESTNUT',title.upper()))
    return dict(spells=data['summary'],margins=old.prior.hemlock_preview.margins(data))


def verify(*,gallery=False):
    from . import marjoram_hall as hall,marjoram_knee as knee
    check(all(m.read(k)==v for k,v in m.images().items()),'Mixed Marjoram builds')
    report=dict(sha256=m.SHA,hall=hall.verify(),door=marjoram_route.gallery() if gallery else marjoram_route.verify(),
                journey=journey(),town=marjoram_town.town(),palette=marjoram_town.palette(),routing=probes(),
                sources=tracker(),guest=guest(),bedroom=bedroom(),wallet=wallet(),formation=formation(),
                sarah=prior.old.previous.sarah(root/'keyboard/camp',m.SHA),menus=menus(),keyboard=names(),
                exits=prior.prev.exits_on(root,m.SHA,'marjoram'),safety=safety(),batteries=batteries(),
                knee=knee.joined(write=gallery))
    report.update(spells(gallery=gallery),**routes())
    return report
