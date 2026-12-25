"""Re-record the combined Anise image under its own fingerprints."""
from . import anise as a, clove_suite as v
from .remaster import check

r,s,c,n,game,prior=v.r,v.s,v.c,v.n,v.game,v.prior
ROOT,SHA=a.ROOT,a.SHA


def record(job,root=ROOT):
    data=a.read(root=root)
    if job=='campaign':
        s.record_previous_on(root,data,SHA)
        s.dispatch_on(root,data,SHA)
    elif job=='safety':
        prior.prev.sycamore.save_matrix(root,data)
        s.redwood.record_batteries(root/'batteries',data)
    elif job=='exits':
        s.redwood.h.exits(capture=True,root=root,candidate=SHA,label='anise')
    elif job=='spells':
        prior.prev.spells.capture(root/'spells',data,candidate=SHA,workers=2)
    elif job=='quest':
        n.clue.pair(root/'clue/edit',data)
        for mode in n.rooms.MODES:
            n.rooms.capture(root/'rooms/edit',data,mode,'edit')
    elif job=='town':
        # The active directory and marker probes are already in the root.
        s.record_town(root,data,probes=False)
    else:
        raise ValueError(job)


def check_towns(root=ROOT):
    data=a.read(root=root)
    detail=a.scenes(s.redwood.h.myules.first.SOURCE.read_bytes())
    info=s.town_checks_on(root,data,SHA,detail)
    for category,modes in [('rooms',n.rooms.MODES),('clue',n.clue.MODES)]:
        joined={}
        for mode in modes:
            before,after=[p/category/'edit'/mode for p in (v.ROOT,root)]
            check((before/'sha256.txt').read_text().strip()==v.SHA and
                  (after/'sha256.txt').read_text().strip()==SHA,'Incorrect room image')
            def saved(p):
                return {f.name for f in p.iterdir() if f.suffix in ('.bin','.tsv','.png','.json')}
            names=saved(before)
            check('field.tsv' in names and names==saved(after) and
                  all((before/f).read_bytes()==(after/f).read_bytes() for f in names),
                  'Changed '+category+'/'+mode)
            if category=='rooms':
                joined[mode]=n.rooms.movie(after,SHA,mode,True)[2]
            else:
                joined[mode]=n.clue.read(after,SHA,mode,True)[0][-1][1]
        info[category]=joined
    return info


def palace(root=ROOT):
    def twin(_,folder):
        actual=root/'combat/trial/khalid'
        check((actual/'sha256.txt').read_text().strip()==SHA,'Wrong Khalid ROM')
        for name in ('field.tsv','boss.z','boss.tsv'):
            check((folder/name).read_bytes()==(actual/name).read_bytes(),'Palace recordings disagree')
        for name in ('boss.z','boss.tsv'):
            check((folder/name).read_bytes()==(v.ROOT/'palace/trial'/name).read_bytes(),'Different palace battle')
    return s.redwood.h.palace(root,candidate=SHA,scenes=a.scenes,compare_battle=twin)


def tracker(root=ROOT):
    from . import story_map
    return story_map.write(root,root/'extra',SHA,'Anise',throne=True,audience='anise',palace=root/'palace')


def controls():
    return dict(plain=a.road.parent(),five=a.road.clove_actions.aligned(a.road.parent()),
                seven=a.peck.pair_images()[1],**{key:a.read(key)for key in a.DIGESTS if key!='test'})


def capture_timing(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    import shutil
    spells=prior.prev.spells
    def run(key,img):
        folder=root/'timing'/key
        folder.mkdir(parents=True)
        (folder/'test.sfc').write_bytes(img)
        shutil.copyfile(spells.REFERENCE/'start.mss',folder/'start.mss')
        spells.titles.m.art.spell_menu.capture(folder/'none',img,script='magnolia_slots.lua',
                                               tavern_hold=5850,last=12601)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(run,key,img) for key,img in controls().items()]
        for job in jobs:
            job.result()


def campaign(root=ROOT):
    data=a.read(root=root)
    result=game.m.campaign_results(root,data,candidate=SHA)
    result.update(menus=s.panels(root,data,candidate=SHA),
                  keyboard=game.b.camp(root/'keyboard',data,candidate=SHA),
                  wallet=game.wallet(root,data,candidate=SHA),pub=s.redwood.pub(root,candidate=SHA))
    return result


def timing(root=ROOT):
    spells=prior.prev.spells
    old,new=[d/'spells' for d in (v.ROOT,root)]
    altered={}
    for path,_ in spells.jobs():
        if not (old/path/'light.tsv').exists():
            continue
        _,delta=spells.blanking(old/path/'light.tsv',new/path/'light.tsv')
        if delta:
            altered[path]=delta
    check(altered=={'none':[[895,10256,774,790],[896,10256,200,216],[899,10258,802,788],
                            [900,10258,228,208],[901,10259,778,776],[902,10259,204,196],
                            [903,10260,772,784]]},'Unreviewed spell trace')
    replay={}
    for key,img in controls().items():
        folder=root/'timing'/key
        dest=folder/'none'
        check((folder/'test.sfc').read_bytes()==img and (folder/'start.mss').read_bytes()==
              (spells.REFERENCE/'start.mss').read_bytes() and (dest/'sha256.txt').read_text().strip()==r.sha(img),
              'Wrong timing control')
        ref=old if key in ('plain','no-names') else new
        def files(d):
            return {x.name for x in d.iterdir() if x.suffix in ('.tsv','.srm','.bin') or x.name=='speech.png'}
        names=files(dest)
        check('light.tsv' in names and names==files(ref/'none'),'Missing timing files')
        spells.w._match(ref/'none',dest,names)
        replay[key]=ref.parent.name
    return dict(changes=altered,replays=replay)


def verify(root=ROOT):
    from . import anise_combat, hemlock_preview
    from concurrent.futures import ThreadPoolExecutor
    images=a.images()
    check({k:r.sha(img)for k,img in images.items()}==a.DIGESTS and
          all(a.read(k,root)==img for k,img in images.items()),'Different Anise files')
    data=images['test']
    with ThreadPoolExecutor(2) as pool:
        safety=pool.submit(game.m.s.safety,root/'safety',data,audience='anise')
        story=pool.submit(tracker,root)
        towns=check_towns(root)
        boss=palace(root)
        spells=prior.prev.spells.verify(root/'spells',candidate=SHA)
        info=dict(sha256=SHA,road=a.route_check(root),combat=anise_combat.verify(root/'combat'),
                  palace=boss,town=towns,roster=a.menu.verify_joined(root/'roster',images['no-roster'],data),
                  spells=spells['summary'],margins=hemlock_preview.margins(spells),timing=timing(root),
                  formation=n.settings.forms.verify(root/'formation',data,repeat_one=root/'repeat/one/trial'),
                  batteries=s.redwood.batteries(root,candidate=SHA),
                  exits=s.redwood.h.exits(root=root,candidate=SHA,label='anise'),
                  sources=story.result(),safety=safety.result())
    info.update(campaign(root))
    return info
