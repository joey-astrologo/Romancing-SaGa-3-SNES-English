"""Verify private Nutmeg controls and replay the long cartridge checks."""
from . import nutmeg as n, cinnamon_suite as prev
from .remaster import check

ROOT,SHA,r,s=n.ROOT,n.SHA,n.r,n.s
battle=n.battle


def extras(root,data):
    prev.sycamore.save_matrix(root,data)
    s.redwood.record_batteries(root/'batteries',data)
    s.redwood.h.exits(capture=True,root=root,candidate=SHA,label='nutmeg')


def opening(root,data):
    s.record_previous_on(root,data,SHA)
    s.dispatch_on(root,data,SHA)


def menus(root,data):
    n.settings.forms.capture(root/'formation',data)
    s.skills.skill._replay(root/'skills',s.minus_skills(data),data)
    prev.spells.capture(root/'spells',data,candidate=SHA,workers=2)
    result=prev.spells.audit(root/'spells',candidate=SHA)
    check(result['brightness']==prev.spells.PHASES[SHA],'Different spell timing')


def head_only(parent):
    return s.redwood.yew.join(parent,battle.CART.read_bytes(),battle.edits(battle.CART.read_bytes()))


def fights(root,data,*,build=n):
    from concurrent.futures import ThreadPoolExecutor
    parent=build.read('no-battle',root)
    head=head_only(parent)
    folder=root/'battle'
    def record(label,rom):
        d=folder/label
        d.mkdir(parents=True,exist_ok=True)
        with (d/'test.sfc').open('xb') as f:
            f.write(rom)
        battle._mesen(d,rom,'cinnamon_actions.lua' if label in ('control','headbutt') else 'cinnamon_impale.lua')
        if label in ('control','wide'):
            for i in range(8):
                battle.a.k.s.forest.capture(folder,label,rom,i,follow=True)
            for key in battle.a.CAMP:
                battle.a.k.route(d,rom,*key)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(record,lab,rom) for lab,rom in
              [('headbutt',head),('impale-base',head),('control',parent),('wide',data)]]
        for job in jobs:
            job.result()


def fights_check(root=ROOT,*,build=n):
    folder=root/'battle'
    parent=build.read('no-battle',root)
    data=build.read(root=root)
    head=head_only(parent)
    joined=s.redwood.yew.join(head,head,battle.impale_edits(head))
    matched=build is not n and root==build.FINAL
    if matched:
        from . import clove_impale
        joined=clove_impale.snow(joined)
    check(joined==data,'Different Impale join')
    pair=(folder/'control',folder/'wide')
    images=(parent,data)
    probes={'Headbutt':battle._probe((pair[0],folder/'headbutt'),(parent,head),'Headbutt'),
            'Impale':battle._probe((folder/'impale-base',pair[1]),(head,data),'Impale',matched=matched)}
    boss=battle.verify_palace(folder,parent,data)
    def same(_,path):
        control=pair[1]/'palace'
        names={p.name for p in path.iterdir() if p.is_file()}
        check({'boss.tsv','boss.z','field.tsv'}<=names and
              {p.name for p in control.iterdir() if p.is_file()}==names|{'memory.z','screens.z'} and
              all((control/f).read_bytes()==(path/f).read_bytes() for f in names),'Different palace replay')
    palace=s.redwood.h.palace(root,candidate=r.sha(data),scenes=build.scenes,compare_battle=same)
    return dict(probes=probes,boss=boss,palace=palace,
                forest=sum(battle.a._forest(pair,images,i) for i in range(8)),
                camp=[battle._camp(pair,images,k,matched=matched) for k in battle.a.CAMP])


def towns(root=ROOT):
    from . import pidona_stay
    image=n.read(root=root)
    info=n.scenes(s.redwood.h.myules.first.SOURCE.read_bytes())
    result=s.town_checks_on(root,image,SHA,info)
    result['clues']=n.clue.verify_pair(root/'clue',n.read('no-clue',root),image)
    result['times']=n.clue.compare_rooms(root/'clue')
    result['rooms']=n.rooms.verify(root/'rooms',n.read('no-rooms',root),image)
    result['journey']=pidona_stay.verify(root)
    street=(n.c.FIXED/'street/edit/field.tsv').read_bytes()
    check(len(street.splitlines())==27240 and all((root/k/'field.tsv').read_bytes().startswith(street)
          for k in ('rooms/edit/cold','clue/edit/cold')),'Changed controller route to Pidona')
    return result


def tracker(root=ROOT):
    from . import story_map
    return story_map.write(root,root/'extra',SHA,'Nutmeg',throne=True,audience='nutmeg',palace=root/'palace')


def verify(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    from . import hemlock_preview
    files=n.images()
    check({k:r.sha(v) for k,v in files.items()}==n.DIGESTS and
          all(n.read(key,root)==value for key,value in files.items()),'Changed Nutmeg build')
    data=files['test']
    game=s.redwood.h.g
    # The town and palace checks instrument the same selector. Keep them sequential.
    with ThreadPoolExecutor(2) as pool:
        safety=pool.submit(game.m.s.safety,root/'safety',data,audience='nutmeg')
        story=pool.submit(tracker,root)
        town=towns(root)
        fight=fights_check(root)
        v=prev.spells.verify(root/'spells',candidate=SHA)
        phases=timing(root)
        result=dict(sha256=SHA,timing=phases,spells=v['summary'],margins=hemlock_preview.margins(v),
                    menus=s.panels(root,data,candidate=SHA),keyboard=game.b.camp(root/'keyboard',data,candidate=SHA),
                    wallet=game.wallet(root,data,candidate=SHA),pub=s.redwood.pub(root,candidate=SHA),
                    exits=s.redwood.h.exits(root=root,candidate=SHA,label='nutmeg'),
                    batteries=s.redwood.batteries(root,candidate=SHA),battle=fight,town=town,
                    settings=n.settings.verify(root/'menu',files['no-menu'],data),
                    skills=categories(root,data),
                    formation=n.settings.forms.verify(root/'formation',data,repeat_n3=root/'repeat/n3/trial'),
                    sources=story.result(),safety=safety.result())
        result.update(game.m.campaign_results(root,data,candidate=SHA))
    return result


PHASE_PATHS=('assisted/b9','assisted/cb','none')


def recapture(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    import shutil
    data=n.read(root=root)
    parent=n.read('no-battle',root)
    def test_three():
        n.settings.driver.capture(root/'repeat/n3/trial',data,n.settings.forms.forms.seeds()['n3'],
                                  driver='redwood_cycle.lua')
    def selected(key,rom):
        folder=root/'timing'/key
        folder.mkdir(parents=True)
        (folder/'test.sfc').write_bytes(rom)
        spells=prev.spells
        shutil.copyfile(spells.REFERENCE/'start.mss',folder/'start.mss')
        for name,script in spells.jobs():
            if name not in PHASE_PATHS:
                continue
            opts=dict(tavern_hold=5850,last=12601) if script=='magnolia_slots.lua' else {}
            spells.titles.m.art.spell_menu.capture(folder/name,rom,script=script,**opts)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(test_three)]
        jobs.extend(pool.submit(selected,k,img) for k,img in
                    [('control',parent),('head',head_only(parent)),('both',data)])
        for job in jobs:
            job.result()


def timing(root=ROOT):
    """Isolate all 36 subscanline changes to the Impale branch."""
    spells=prev.spells
    parent=n.read('no-battle',root)
    head=head_only(parent)
    data=n.read(root=root)
    cases={}
    for path in PHASE_PATHS:
        old,new=[d/'spells'/path for d in (n.c.FIXED,root)]
        changes=spells.blanking(old/'light.tsv',new/'light.tsv')[1]
        peak=max(abs(a-b) for _,_,a,b in changes)
        check((len(changes),peak)==((10 if path=='none' else 13),16),'Unexpected blanking delta')
        for label,rom,ref in [('control',parent,old),('head',head,old),('both',data,new)]:
            folder=root/'timing'/label
            d=folder/path
            check((folder/'test.sfc').read_bytes()==rom and
                  (folder/'start.mss').read_bytes()==(spells.REFERENCE/'start.mss').read_bytes() and
                  (d/'sha256.txt').read_text().strip()==r.sha(rom),'Different spell control')
            def files(place):
                return {x.name for x in place.iterdir() if x.suffix in ('.tsv','.srm','.bin') or x.name=='speech.png'}
            names=files(ref)
            check('light.tsv' in names and names==files(d),'Incomplete spell controls')
            spells.w._match(ref,d,names)
        cases[path]=dict(changes=len(changes),peak=peak)
    return cases


def categories(root,data):
    # The first comparison recorded a further endFrame callback after "done".
    # Use an independent, full recording for the release check and bind it to
    # every timed sample and memory capture of the original control.
    first,repeat=[folder/'skills/equipment/before' for folder in (root,root/'repeat')]
    suffix=(b'3360\tbeam\t128 225 878\n3360\tbeam\t15 242 854\n'
            b'3361\tstate\t0706 0911 0123 0148 0148 05 00 CC 08 02 25\n')
    check((first/'trace.tsv').read_bytes()==(repeat/'trace.tsv').read_bytes()+suffix,
          'Different Skills control trace')
    n.settings.forms.same_files(first,repeat,{'.srm','.vram','.party','.txt'})
    return s.skills.skill._verify(root/'repeat/skills',s.minus_skills(data),data)
