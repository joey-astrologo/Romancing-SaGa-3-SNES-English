"""Record the common private-cartridge checks on the corrected Cinnamon image."""
from . import cinnamon as c, chestnut_spells as spells, sycamore
from .remaster import check

r,s=c.r,c.s
ROOT,SHA=c.FIXED,c.REPAIR


def image(root=ROOT):
    data=(root/'test.sfc').read_bytes()
    check(r.sha(data)==SHA,'Unexpected Cinnamon file')
    return data


def compatibility(root=ROOT):
    data=image(root)
    sycamore.save_matrix(root,data)
    s.redwood.record_batteries(root/'batteries',data)


def battle(root=ROOT):
    data=image(root)
    base=(root/'no-bird.sfc').read_bytes()
    c.bird.capture(root/'bird',base,data,workers=2)
    c.bird.gallery(root/'bird',base,data)


def casts(root=ROOT):
    data=image(root)
    spells.capture(root/'spells',data,candidate=SHA,workers=2)
    result=spells.audit(root/'spells',candidate=SHA)
    check(result['brightness']==spells.PHASES[s.redwood.SHA],'Different battle timing')



def capture_light(root=ROOT,*,canopy=False):
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    def record(side):
        src=root/'bird'/side
        data=(src/'test.sfc').read_bytes()
        for phase in (("canopy",) if canopy else ("light/first","light/shift")):
            d=root/phase/side
            d.mkdir(parents=True)
            shutil.copy(src/'start.mss',d/'start.mss')
            s.actions.b.shortcuts.spell_menu.capture(d/'defend',data,script="cinnamon_canopy.lua" if canopy else "cinnamon_bird_light.lua",
                                                      last=13300,tavern_hold=5850)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(record,('probe','post')))


def scenes(base):
    town=s.scenes(base)
    more=c.street.compile_event(c.street.SOURCE.read_bytes())
    marks=set(more['marks'])
    check(len(marks)==37 and marks.isdisjoint(town['bits']) and
          set(more['bits'])-marks<=set(town['bits']) and town['events'].keys().isdisjoint(more['events'])
          and all(any(lo<=a<hi for lo,hi in more['events'].values()) for a in marks),'Street overlap')
    town['bits']=sorted(set(town['bits'])|marks)
    town['events'].update(more['events'])
    town['marks'].extend(more['marks'])
    check(len(town['bits'])==2577 and len(town['events'])==44,'Incomplete Cinnamon routing')
    return town


def canopy(root,base,data):
    times=(*range(10584,10600),*range(13190,13201))
    for path in ('light/first','light/shift','canopy'):
        pair=[root/path/k for k in ('probe','post')]
        c.bird._probe(pair,(base,data),'')
        dirs=[p/'defend' for p in pair]
        if path=='canopy':
            check(r.sha(s.actions.SAME(dirs,'13200.png'))==c.bird.CANOPY_END,
                  'Unconfirmed last Defend picture')
        else:
            snapshots=b''.join(s.actions.SAME(dirs,f'{t}.bin',66592)for t in times)
            check(r.sha(snapshots)=='a45cb40e7be0d65be0ea320991d792f35fcce582d528e17c69def8cf8e14ac90',
                  'Different Defend graphics memory')
    return dict(runs=6,samples=len(times),end=c.bird.CANOPY_END)


def battles(root,base,data):
    v=c.bird.verify(root/'bird',base,data)
    v['canopy']=canopy(root,base,data)
    def boss(_,path):
        control=root/'bird/post/palace'
        files=lambda d:{p.name for p in d.iterdir() if p.is_file()}
        names=files(control)
        check({'boss.tsv','boss.z','field.tsv'}<=names==files(path) and all(
            (control/f).read_bytes()==(path/f).read_bytes() for f in names),'Different Khalid palace')
    v['palace']=s.redwood.h.palace(root,candidate=SHA,scenes=scenes,compare_battle=boss)
    return v


def tracker(root=ROOT):
    from . import story_map
    return story_map.write(root,root/'extra',SHA,'Cinnamon',throne=True,
                           audience='cinnamon',palace=root/'palace')


def verify(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    from . import hemlock_preview,sequoia_formations as menu
    files=c.corrected()
    data=image(root)
    check(all((root/(name+'.sfc')).read_bytes()==rom for name,rom in files.items()),'Wrong study images')
    g=s.redwood.h.g
    info=scenes(s.redwood.h.myules.first.SOURCE.read_bytes())
    with ThreadPoolExecutor(3) as pool:
        safety=pool.submit(g.m.s.safety,root/'safety',data,audience='cinnamon')
        story=pool.submit(tracker,root)
        town=pool.submit(s.town_checks_on,root,data,SHA,info)
        v=spells.verify(root/'spells',candidate=SHA)
        check(v['brightness']==spells.PHASES[s.redwood.SHA],'Spell timing changed')
        results=dict(sha256=SHA,spells=v['summary'],margins=hemlock_preview.margins(v),
                 menus=s.panels(root,data,candidate=SHA),keyboard=g.b.camp(root/'keyboard',data,candidate=SHA),
                 wallet=g.wallet(root,data,candidate=SHA),pub=s.redwood.pub(root,candidate=SHA),
                 exits=s.redwood.h.exits(root=root,candidate=SHA,label='cinnamon'),
                 batteries=s.redwood.batteries(root,candidate=SHA),battle=battles(root,files['no-bird'],data),
                 skills=s.skills.skill._verify(root/'skills',s.minus_skills(data),data),
                 formation=menu.verify(root/'formation',data),
                 town=town.result(),sources=story.result(),safety=safety.result())
        results.update(g.m.campaign_results(root,data,candidate=SHA))
    # Both checks temporarily replace the same interpreter decoder, so run them in sequence.
    results['street']=c.street_checks(root/'street',files['no-street'],data)
    return results


def report():
    import json
    v=verify()
    (ROOT/'suite.json').write_text(json.dumps(v,indent=2)+'\n')
    print(v['sources'])


if __name__=='__main__':
    import sys
    {'save':compatibility,'battle':battle,'casts':casts,'verify':report,'light':capture_light,
     'canopy':lambda:capture_light(canopy=True)}[sys.argv[1]]()
