"""Run Clove on the same controller, save, spell and display checks as Nutmeg."""
from concurrent.futures import ThreadPoolExecutor
from . import clove as c, nutmeg_suite as prior
from .remaster import check

r,ROOT,SHA,s,n=c.r,c.FINAL,c.RESTORED,c.s,c.n
game=s.redwood.h.g


def record(job,root=ROOT):
    data=c.read(root=root)
    if job=='campaign':
        s.record_previous_on(root,data,SHA)
        s.dispatch_on(root,data,SHA)
    elif job=='safety':
        prior.prev.sycamore.save_matrix(root,data)
        s.redwood.record_batteries(root/'batteries',data)
        s.redwood.h.exits(capture=True,root=root,candidate=SHA,label='clove-snow')
    elif job=='menu':
        n.settings.forms.capture(root/'formation',data)
        s.skills.skill._replay(root/'skills',s.minus_skills(data),data)
        n.settings.replay(root/'menu',c.read('no-menu',root),data)
        c.shop.replay(root/'shop',c.read('no-shop',root),data)
    elif job=='spells':
        prior.prev.spells.capture(root/'spells',data,candidate=SHA,workers=2)
    elif job=='forge':
        from . import clove_forge
        clove_forge.replay(root/'forge',path=root)
    elif job=='quest':
        quest(root,data)
    elif job=='fights':
        prior.fights(root,data,build=c)
        palace(root,data)
    elif job=='town':
        s.record_town(root,data)
    else:
        raise ValueError(job)


def quest(root,data):
    from . import pidona_door as d
    # Recreate the room checkpoint on the joined cartridge, including the
    # purchase and free-night dialogue. Compare all 17 names from that state.
    q=n.clue
    q.pair(root/'clue/edit',data)
    checkpoint=root/'clue/edit/cold/entry.bin'
    q.g.h._capture(root/'entry',data,SHA,'entry',str(checkpoint.resolve()),module='tools.pidona_door')
    quest_pairs(root,data)


def check_entry(root):
    d=c.door.door
    check(r.sha((root/'entry/room.bin').read_bytes())=='6bae6f231483010cb82f67561b7eedf1c565e459e2873455e5122f186d561eea',
          'Different room checkpoint')
    for tick in (35900,35902):
        old,new=[(path/'entry'/f'w{tick}.bin').read_bytes() for path in (d.ROOT,root)]
        check(len(old)==len(new)==131072 and [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==list(range(0x1f77,0x1f7b)),
              'Unexpected room state outside the shop return stack')


def quest_pairs(root,data):
    check_entry(root)
    q=n.clue
    def upstairs(key):
        rom=c.read(key,root)
        for mode in c.door.MODES:
            q.g.h._capture(root/'door'/key/mode,rom,r.sha(rom),mode,
                           str((root/'entry/room.bin').resolve()),module='tools.pidona_muse')
    def inn():
        for mode in n.rooms.MODES:
            n.rooms.capture(root/'rooms/edit',data,mode,'edit')
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(inn),pool.submit(upstairs,'test'),pool.submit(upstairs,'no-door')]
        for job in jobs:
            job.result()


def palace(root,data):
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(n.battle.palace,root/'battle'/key/'palace',image)
              for key,image in [('control',c.read('no-battle',root)),('wide',data)]]
        for job in jobs:
            job.result()
    n.battle.verify_palace(root/'battle',c.read('no-battle',root),data,write=True)


def doors(root=ROOT):
    check_entry(root)
    info=c.door.compile_event(n.read())
    cases={}
    for mode in c.door.MODES:
        cases[mode]=c.door.verify_scene(root/'door/no-door'/mode,root/'door/test'/mode,mode,
                                       info,c.FINAL_DIGESTS['no-door'],SHA)
    return dict(frames=len(cases)*2520,pauses=cases,release=2114)


# The shop changes the return stack in Pidona. Pin each complete trace and
# compare every field other than the full WRAM digest to the prior run.
FIELD={
    'cold':'621880b2f4b6c7cb7a7e39d171ab6fe73d4481140324a13498c006532f8fcdf5',
    'clue':'d215e00f344a6548ea633e04993bc9e9b56290a4a42f22cbe5195f5affc5b979',
    'nosale':'a0a415a39db36b9139ba867508aa0b3ffb20603f82e1c234c23e672201e249b0',
    'nohint':'fc548557edd99c8b80d28ccedfd9ea92bd76407270b6a7092825c188de5109d5',
    'entry':'705cc0bd7b852737af1d5b2b39a5fb1fb6c9972704752f6e569ae4d0782de1b5'}


def pairs(old,new,mode):
    for folder,sha in ((old,n.SHA),(new,SHA)):
        check((folder/'sha256.txt').read_text().strip()==sha,'Wrong inn ROM')
    def files(path):
        return {f.name for f in path.iterdir() if f.suffix in ('.tsv','.json','.png','.bin')}
    names=files(old)
    check('field.tsv' in names and names==files(new),'Missing inn data')
    for name in names:
        a,b=(old/name).read_bytes(),(new/name).read_bytes()
        if mode in FIELD and name=='field.tsv':
            check(r.sha(b)==FIELD[mode],'Different shop trace')
            def gameplay(data):
                for row in data.splitlines():
                    v=row.split()
                    check(len(v)==15,'Wrong field width')
                    yield v[:12]+v[13:]
            check(list(gameplay(a))==list(gameplay(b)),'Changed route after shopping')
        elif name=='room.bin' and mode=='entry':
            check_entry(new.parent)
        elif name.startswith('w') and name.endswith('.bin') and a!=b:
            offsets=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
            check(len(a)==len(b)==131072 and mode in FIELD and
                  offsets==([0x1f59] if mode=='nohint' else list(range(0x1f77,0x1f7b))),
                  'Changed state outside shop stack')
        else:
            check(a==b,'Changed '+str(new/name))
    return len(names)


def towns(root=ROOT):
    info=c.scenes(s.redwood.h.myules.first.SOURCE.read_bytes())
    result=s.town_checks_on(root,c.read(root=root),SHA,info)
    rooms={}
    for mode in n.rooms.MODES:
        key='rooms/edit/'+mode
        pairs(n.ROOT/key,root/key,'room-'+mode)
        rooms[mode]=n.rooms.movie(root/key,SHA,mode,True)[2]
    clues={}
    for mode in n.clue.MODES:
        key='clue/edit/'+mode
        pairs(n.ROOT/key,root/key,mode)
        rows,_=n.clue.read(root/key,SHA,mode,True)
        clues[mode]=rows[-1][1]
    result.update(rooms=rooms,clues=clues,upstairs=pairs(c.door.door.ROOT/'entry',root/'entry','entry'),
                  door=doors(root))
    return result


def tracker(root=ROOT):
    from . import story_map
    return story_map.write(root,root/'extra',SHA,'Clove',throne=True,audience='clove',palace=root/'palace')


def check_menus(root=ROOT):
    from . import clove_forge
    data=c.read(root=root)
    return dict(shop=c.shop.verify(root/'shop',c.read('no-shop',root),data,source=n.read()),
                settings=n.settings.verify(root/'menu',c.read('no-menu',root),data),
                forge=clove_forge.verify(root/'forge',path=root),
                skills=s.skills.skill._verify(root/'skills',s.minus_skills(data),data),
                formation=n.settings.forms.verify(root/'formation',data))


def verify(root=ROOT):
    from . import clove_forest, clove_impale, hemlock_preview, thomas_pidona as th
    files=c.restored()
    check({k:r.sha(v) for k,v in files.items()}==c.FINAL_DIGESTS
          and all(c.read(k,root)==v for k,v in files.items()),'Changed Clove build')
    data=files['test']
    with ThreadPoolExecutor(2) as pool:
        safety=pool.submit(game.m.s.safety,root/'safety',data,audience='clove')
        story=pool.submit(tracker,root)
        # These two instrument the same event selector.
        town=towns(root)
        fight=prior.fights_check(root,build=c)
        spells=prior.prev.spells.verify(root/'spells',candidate=SHA)
        result=dict(sha256=SHA,town=town,battle=fight,diagnostic=clove_forest.verify(),
                    peck=clove_impale.peck(),thomas=th.verify('snow'),comparison=th.compare(),
                    spells=spells['summary'],margins=hemlock_preview.margins(spells),
                    menus=s.panels(root,data,candidate=SHA),keyboard=game.b.camp(root/'keyboard',data,candidate=SHA),
                    wallet=game.wallet(root,data,candidate=SHA),pub=s.redwood.pub(root,candidate=SHA),
                    batteries=s.redwood.batteries(root,candidate=SHA),sources=story.result(),safety=safety.result())
        result.update(check_menus(root))
        result.update(game.m.campaign_results(root,data,candidate=SHA))
        result['exits']=s.redwood.h.exits(root=root,candidate=SHA,label='clove-snow')
    return result
