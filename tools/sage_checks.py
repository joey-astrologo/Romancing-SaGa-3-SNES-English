"""Check Sage against the aligned Thyme controls and the original event source."""
from . import sage as s, sage_guest, thyme_checks as prev
from .remaster import check

r,t,root=s.r,s.t,s.FINAL
ROUTING=dict(slots=3072,bank53=4055,bank55=391,samples=229379)


def journey():
    old,new=t.ALIGNED/'route',root/'route'
    prev.prev.route.recording(new,s.SHA,t.SHOTS)
    check(r.sha((new/'field.tsv').read_bytes())==t.TUNED_TRACE,'Thomas route changed')
    for key in ('field.tsv','core.json',*(f't{i}.png' for i in t.SHOTS),*(f'w{i}.bin'for i in t.b.road.RAM)):
        check((old/key).read_bytes()==(new/key).read_bytes(),'Different replay data '+key)
    report=prev.journey(t.ALIGNED)
    return dict(report,sha256=s.SHA,buttons=[],stills=len(t.SHOTS))


def tracker():
    from . import story_map
    return story_map.write(root,root/'extra',s.SHA,'Sage',throne=True,audience='sage',palace=root/'palace')


def town():
    return prev.town_on(root,s.read(),s.SHA,s.scenes,expected_high=803)


def palace():
    return prev.palace_on(root,s.SHA,s.scenes,expected_high=803)


def exits():
    return prev.exits_on(root,s.SHA,'sage-aligned')


def funds():
    return prev.funds_on(root,s.read(),s.SHA)


def campaign():
    return prev.campaign_on(root,s.read(),s.SHA)


def spells():
    from . import chestnut_spells,hemlock_preview
    report=chestnut_spells.verify(root/'spells',candidate=s.SHA)
    def logs(path):
        return {p.relative_to(path):p.read_bytes() for p in (path/'spells').rglob('light.tsv')}
    current=logs(root)
    check(len(current)==80 and current==logs(t.ALIGNED),'Spell lighting changed since Thyme')
    return dict(spells=report['summary'],margins=hemlock_preview.margins(report))


def sarah(folder=root/'keyboard/camp',candidate=s.SHA):
    """Retain the earlier mismatch as a regression control for the punctuation lookup."""
    import zlib
    from itertools import groupby
    sources=[(t.ALIGNED/'keyboard/camp',t.TUNED),(s.ROOT/'sarah/story',r.sha(s.bedroom.build(s.battle.parent(),timed=False))),
             (s.ROOT/'sarah/ea',r.sha(s.bedroom.build(s.battle.parent()))),(folder,candidate)]
    def data(path,digest):
        base=path/'sarah/Luna'
        check((base/'sha256.txt').read_text().strip()==digest,'Unrelated Sarah cartridge')
        keys=zlib.decompress((base/'states.z').read_bytes())
        check(len(keys)==35870*1283,'Short Sarah states')
        rows=(base/'trace.tsv').read_text().splitlines()
        check(len(rows)==35870 and all(int(x.split()[0])==i for i,x in enumerate(rows,1130)),'Missing Sarah frame')
        transitions=[(name,int(next(traces).split()[0]))for name,traces in groupby(rows,key=lambda v:v.split()[1])]
        return keys,transitions,rows
    before,bad,solo,after=(data(*pair) for pair in sources)
    check(before==solo==after,'Sarah replay drift')
    # The rejected run stays in battle. The driver responds to the different
    # scene after the first divergent exit. No earlier input can explain it.
    pulses=[(i,x,y)for i,(x,y)in enumerate(zip(before[0][1282::1283],bad[0][1282::1283]),1130) if x!=y]
    check(len(pulses)==157 and pulses[0][0]==25499 and pulses[-1][0]==30152 and
          all({a,b}=={8,255} for _,a,b in pulses),'Different rejected Sarah inputs')
    check(r.sha(before[0])=='12358290c5adfe2299b84f35315dc1af4c4a0f457ca0115d16fb51a537de95c6' and
          r.sha(bad[0])=='1b3ae7f6a5d9bfa3e210c68deb665053f4d3502883c71d4cd7529f16408a1dfb',
          'Unreviewed Sarah control')
    first=next(i for i,(x,y)in enumerate(zip(before[2],bad[2]),1130)if x!=y)
    check(first==24996 and ('B42',first)in before[1] and ('B42',27132)in bad[1],
          'Unknown battle timing difference')
    return dict(samples=len(before[2]),battle_exit=first,rejected_exit=27132)


def formations():
    from . import sequoia_formations
    return sequoia_formations.verify(root/'formation',s.read(),compact=True,thyme=True)


def guest():
    return sage_guest.verify(root/'guest',s.read(),s.bedroom.event(s.battle.parent()))


def battle():
    return s.battle.verify(root/'combat',s.read('no_battle'),s.read(),prior=True)


def warehouse():
    return s.menu.verify(root/'warehouse',s.read('no_menu'),s.read())


def safety():
    from . import sycamore
    return sycamore.safety(root/'safety',s.read(),audience='sage')


def batteries():
    from . import saffron_imports
    return saffron_imports.verify(root,s.SHA)


def verify():
    images=s.images()
    check(all(s.read(name)==value for name,value in images.items()),'Wrong comparison images')
    report=dict(sha256=s.SHA,journey=journey(),guest=guest(),sources=tracker(),town=town(),palace=palace())
    check(report['town']['routing']==report['palace']['routing']==ROUTING,'Incomplete route probes')
    from . import sage_inn
    report['inn']=sage_inn.verify()
    report.update(wallet=funds(),exits=exits(),sarah=sarah(),battle=battle(),warehouse=warehouse(),formation=formations())
    report.update(campaign())
    report.update(spells())
    report.update(safety=safety(),batteries=batteries())
    return report
