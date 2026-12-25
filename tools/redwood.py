"""Private combined recruitment, alias, ferry and Kick trial over Hemlock."""
from . import hemlock_third as contact, hemlock_aliases as names, hemlock_alias_digits as digits
from . import hemlock_kick as kick, myules_ferry as ferry, yew
from .remaster import check

h,r=contact.h,contact.r
ROOT=r.WORK/'redwood/trial'
COMPACT='0fe5f3502ca05f2d9d193a0562a63a04ea73db3f365608f9fc7a551ae072294c'


def images(base):
    third=contact.build(base)
    aliases=names.apply(third)
    menu=digits.apply(aliases)
    check(r.sha(aliases)==names.SHA and r.sha(menu)==COMPACT,'Unexpected menu composition')
    boat,raw=h.myules.catalpa.add_scene(menu,third,ferry)
    battles=kick.edits(base)
    check(yew.join(base,base,battles)==kick.apply(base),'Changed Kick layer')
    before=yew.join(menu,base,battles)
    result=yew.join(boat,base,battles)
    reverse=yew.join(yew.join(yew.join(raw,base,battles),third,names.edits(third)),aliases,digits.edits(aliases))
    check(result==reverse==h.myules.catalpa.add_scene(before,third,ferry)[0],'Redwood layer collision')
    return {'test':result,'no-kick':boat,'no-ferry':before}


def prepare(root=ROOT):
    builds=images((h.FINAL/'test.sfc').read_bytes())
    root.mkdir(parents=True,exist_ok=True)
    for label,image in builds.items():
        path=root/(label+'.sfc')
        if not path.exists():
            with path.open('xb')as f:
                f.write(image)
        check(path.read_bytes()==image,'Unexpected file '+str(path))
    return builds['test']


SHA='dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6'
CONTROLS={'no-kick':'3d015c7e2d4fc70e64f59f52dcf6069223342704e0dd1ebdcc6bd7d47f74684c',
          'no-ferry':'7fa3b7783d4fe44c0b12c3c4c61d2c22285f4fd16eec39807c76198e18df4629'}


def scenes(base):
    town=h.myules.scenes(base)
    for part,source,count in ((contact.third,h.FINAL/'test.sfc',329),(ferry,ferry.SOURCE,86)):
        more=part.compile_event(source.read_bytes())
        marks=set(more['marks'])
        check(len(marks)==count and marks.isdisjoint(town['bits'])
              and town['events'].keys().isdisjoint(more['events'])
              and set(more['bits'])==set(town['bits'])|marks
              and all(any(a<=pc<b for a,b in more['events'].values()) for pc in marks),
              'Redwood selector collision')
        town['events'].update(more['events'])
        town['marks'].extend(more['marks'])
        town['bits']=more['bits']
    check(len(town['events'])==37 and len(town['bits'])==2438,'Incomplete scenes')
    return town


def ledger():
    records=contact.third.LINES
    slots=(0x8cf,)*6+(0x8d0,*range(0x8dc,0x8e7),*range(0x8e8,0x8ed))
    check(len(slots)==len(records)==23 and set(slots)==set(contact.third.NATIVE),'Incomplete aliases')
    # 57959 is a continuation marker with no English text.
    boat=(0x4c2,)*3+(0x4c5,0x4c5,0x4c6,0x4c6,0x4d2,0x4d3,0x4d4)
    lines=[n for n in ferry.LINES if n!=57959]
    check(len(lines)==len(boat) and set(boat)==set(ferry.NATIVE),'Incomplete ferry')
    return dict((*zip(records,slots),*zip(lines,boat)))


def tracker(root=ROOT):
    return h.g.previous.story_map.write(root,root/'extra',SHA,'Redwood',throne=True,
                                      audience='redwood',palace=root/'palace')


def checked(root=ROOT):
    files=images((h.FINAL/'test.sfc').read_bytes())
    check({k:r.sha(v) for k,v in files.items()}==dict(CONTROLS,test=SHA)
          and all((root/(k+'.sfc')).read_bytes()==v for k,v in files.items()),'Unexpected Redwood images')
    return files


def batteries(root=ROOT,*,candidate=SHA,status_check=None):
    from PIL import ImageChops
    from . import myules_persistence as p
    runs={}
    cold=(p.ROOT/'first/battery.bin').read_bytes()
    for lib in p.CORES:
        d=root/'batteries'/lib
        seed=p.inspect(d/'new',candidate,lib,'cold')
        if lib=='snes9x':
            check(seed==cold,'Wrong natural recruitment')
        else:
            p.extended_slot(seed,cold)
        p.inspect(d/'restart',candidate,lib,'cold',seed)
        n=seed[45]-33
        for screen in p.BOX:
            p.validate_name(p.picture(d/'restart',screen),screen,n,lib)
        p.validate_name(p.picture(d/'new','party'),'party',n,lib)
        runs[lib]=dict(name=names.NAMES[n],battery=r.sha(seed))
        for i in range(8):
            path=d/str(i)
            old=p.ROOT/'aliases'/lib/str(i)
            saved=(p.ROOT/f'roll{i}/battery.bin').read_bytes()
            p.validate_roll(i,saved,cold)
            p.inspect(path,candidate,lib,i,saved)
            for screen in p.BOX:
                p.validate_name(p.picture(path,screen),screen,i,lib)
            for screen in ('restored','load','status'):
                filename=screen+'.png'
                if screen=='status' and status_check is not None:
                    check(status_check(old,path,i,lib) is True,'Changed imported status')
                else:
                    check((old/filename).read_bytes()==(path/filename).read_bytes(),'Changed imported '+screen)
            original,trial=p.picture(old,'party'),p.picture(path,'party')
            box=ImageChops.difference(original,trial).getbbox()
            check(box==(130,72,238 if lib=='bsnes' else 237,79),'Unexpected party changes')
            def ink(im):
                return {(x,y)for y in range(71,80)for x in range(128,240)if im.getpixel((x,y))[0]<120}
            src=p.picture(p.ROOT/'aliases/snes9x'/str(i),'party')
            expected={(x-(16 if 192<=x<208 else 20 if x<160 or 208<=x<224 else 26),y)
                      for x,y in ink(src)}
            if lib=='bsnes':
                expected|={(x+1,y) for x,y in expected}
            check(ink(trial)==expected,'Wrong ten-pixel digits')
    return dict(writes=len(runs),imports=len(runs)*8,restarts=len(runs),cores=runs)


def pub(root=ROOT,*,candidate=SHA):
    part=h.myules.pub
    total=0
    for mode in ('cold','other','cancel',*part.PULSES):
        before,after=(d/'town/pub'/str(mode) for d in (h.FINAL,root))
        check(part.read(before,h.BALANCED,mode)==part.read(after,candidate,mode),'Changed pub state')
        files={p.name for p in before.glob('*.png')}
        check(files and files=={p.name for p in after.glob('*.png')} and all(
              (before/name).read_bytes()==(after/name).read_bytes() for name in files),'Changed pub pictures')
        total+=len(files)
    return total


def record_batteries(root,image):
    from . import myules_saves as s
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(s.capture,root/lib/str(i),image,lib,s.ROOT/f'roll{i}/battery.bin',i)
              for i in range(8)for lib in s.r.LIBRETRO]
        for j in jobs:
            j.result()
    for lib in s.r.LIBRETRO[::-1]:
        p=root/lib
        s.capture(p/'new',image,lib)
        s.capture(p/'restart',image,lib,p/'new/battery.bin')


def earlier(root=ROOT):
    from . import hemlock_preview as parent
    from . import chestnut_spells as spells
    from concurrent.futures import ThreadPoolExecutor
    g=h.g
    image=(root/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Unexpected Redwood')
    with ThreadPoolExecutor(3)as pool:
        safety=pool.submit(g.m.s.safety,root/'safety',image,audience='redwood')
        story=pool.submit(tracker,root)
        campaign=pool.submit(g.m.campaign_results,root,image,candidate=SHA)
        v=spells.verify(root/'spells',candidate=SHA)
        check(v['brightness']==spells.PHASES[h.BALANCED],'Spell timing changed')
        report=dict(sha256=SHA,margins=parent.margins(v),spells=v['summary'],
                    wallet=g.wallet(root,image,candidate=SHA),menus=g.b.c.check_menus(root,image,candidate=SHA),
                    keyboard=g.b.camp(root,image,candidate=SHA),pub=pub(root),
                    exits=h.exits(root=root,candidate=SHA,label='redwood'),
                    safety=safety.result(),sources=story.result())
        report.update(campaign.result())
    return report


def palace(files,root=ROOT):
    from . import redwood_boss
    d=root/'kick-boss'
    boss=redwood_boss.verify(d,files['no-kick'],files['test'])
    def compare(control,trial):
        # Tie each exception to the two full RAM and video replays. This
        # includes the compressed combat dump, not just its index.
        for previous,replay in ((control,d/'control'),(trial,d/'trial')):
            for name in ('field.tsv','boss.tsv','boss.z'):
                check((previous/name).read_bytes()==(replay/name).read_bytes(),
                      'Different throne replay '+name)
    palace=h.palace(root,candidate=SHA,scenes=scenes,compare_battle=compare)
    return dict(palace,boss=boss)


def additions(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    files=checked(root)
    with ThreadPoolExecutor(3)as pool:
        fight=pool.submit(palace,files,root)
        camp=pool.submit(kick.verify,root/'kick',files['no-kick'],files['test'])
        boat=ferry.verify_join(root/'ferry',files['no-ferry'],parent=CONTROLS['no-ferry'],candidate=SHA)
        return dict(ferry=boat,kick=camp.result(),palace=fight.result(),batteries=batteries(root))
