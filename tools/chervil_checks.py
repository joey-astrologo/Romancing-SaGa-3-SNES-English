"""Verify the installed Show of Wonders route, dismissals, notices and earlier playthroughs."""
from . import chervil as v, chervil_counter, tarragon_checks as t, tarragon_show_check as show
from . import marjoram_checks as base, story_map, sycamore, tarragon_forest
from .remaster import check

root,r,scene,pace=v.FINAL,v.r,v.scene,v.pace
members,inn=scene.members,scene.inn


def tracker():
    return story_map.write(root,root/'extra',v.SHA,'Chervil',throne=True,audience='chervil',palace=root/'palace')


def movies():
    baseline=pace.verify_movies()['B']
    for name in pace.NAMES:
        a,b=pace.ROOT/'B'/name,v.ROOT/'movies'/name
        files=t.files(a)
        check((b/'sha256.txt').read_text().strip()==v.SHA and files==t.files(b)
              and all((a/p).read_bytes()==(b/p).read_bytes() for p in files if p.name!='sha256.txt'),
              'Different automatic reply '+name)
    return baseline


def cage(gallery=False):
    d=v.ROOT/'show'
    a,b=v.read('no_cage'),v.read()
    report=show.verify(d,a,b,reference=v.ROOT/'reference')
    report['edges']=show.verify_edges(d,a,b)
    if gallery:
        show.gallery(d,report)
    return report


def dismissals():
    guest=scene.cry.build(v.read('silent'))
    center=scene.party.build(guest)
    trial=v.read()
    ref=v.ROOT/'guest'
    check(all((ref/foo/'sha256.txt').read_text().strip()==r.sha(guest)
              for foo in ('trial/two','markers53','selector')),'Different dismissal controls')
    first=members.verify(v.ROOT/'members',guest,center,reference=ref)
    second=pace.verify_b(v.ROOT/'refusals',center,trial,reference=v.ROOT/'members')
    return dict(members=first,replies=second)


def overnight():
    original=v.wide.matched(scene.party.build(v.read('silent')))
    data=inn.verify(v.ROOT/'inn',base=original,reference=v.ROOT/'pub',versions=('wide',))['wide']
    check(data['sha256']==v.SHA and
          (v.ROOT/'show/trial/walk/field.tsv').read_bytes().startswith(
           (v.ROOT/'inn/female-go-wide/field.tsv').read_bytes()),'Cage path differs from the inn')
    return data


def tables():
    for sub in ('refusals','inn/wide-map','show'):
        folder=v.ROOT/sub
        for name in ('selector/lookups.tsv','markers53/routes.bin'):
            src=folder/name
            check((src.parent/'sha256.txt').read_text().strip()==v.SHA
                  and src.read_bytes()==(root/name).read_bytes()==(root/'palace'/name).read_bytes(),
                  'Inconsistent interpreter routing '+str(src))
    return base.probes(build=v)


def battle(gallery=False):
    g=v.prev.guard
    return g.b._verify(v.ROOT/'battle',v.read('story'),v.read(),gallery,v.battle,g.FIELD,g.DELTA)


def forest():
    diagnosis=tarragon_forest.verify()
    slots=v.clock.verify(v.read(),root,items=tuple(range(8)))
    results=v.clock.snapshots(v.read())
    original=v.clock.snapshots(v.prev.read('story'))
    guarded=v.clock.snapshots(v.prev.read())
    check(set(results)==set(guarded)==set(original),'Missing reward type')
    for case,rows in results.items():
        expected=guarded if case[0]==41 else original
        check(len(rows)==18 and rows==expected[case],'Different reward CPU state '+str(case))
    return dict(slots=slots,snapshots=sum(map(len,results.values())),diagnosis=diagnosis)


def core():
    return dict(safety=sycamore.safety(root/'safety',v.read(),audience='chervil'),
                exits=base.prior.prev.exits_on(root,v.SHA,'chervil'),
                sarah=base.prior.old.previous.sarah(root/'keyboard/camp',v.SHA))


def verify(*,gallery=False):
    check(all(v.read(k)==img for k,img in v.images().items()),'Chervil controls changed')
    info=dict(sha256=v.SHA,pub=chervil_counter.verify(),cage=cage(gallery),inn=overnight(),movies=movies(),
              battle=battle(gallery),forest=forest(),town=t.town(build=v),bedroom=t.bedroom(build=v),
              journey=t.journey(build=v,battle=v.prev.guard),sources=tracker(),routing=tables(),
              squall=t.prior.squall(build=v),**dismissals())
    info.update(core())
    for key in ('formation','guest','wallet','menus','batteries','names'):
        info['keyboard' if key=='names'else key]=getattr(base,key)(build=v)
    info.update(base.spells(build=v,gallery=gallery,title='Chervil'),**t.routes(build=v))
    return info
