"""Exercise the nested B6A/B69 exchanges with the two creation updates."""
from . import catalpa as c, throne_farewell as f, sycamore_portrait as portrait
from .remaster import check

r=c.r
ROOT=r.WORK/'beech'


def combine(parent):
    check(r.sha(parent)==c.SHA,'Expected Catalpa')
    base=f.SOURCE.read_bytes()
    chapter,_=c.add_scene(parent,base,f)
    def setup(rom):
        for module in (portrait.age,portrait):
            source=module.cart()
            changes=module.edits(source)
            check(c.m.s.h.join(source,source,changes)==module.apply(source),'Incomplete study')
            rom=c.m.s.h.join(rom,source,changes)
        return rom
    full=setup(chapter)
    check(full==c.add_scene(setup(parent),base,f)[0],'Creation and scenes overlap')
    return chapter,full


CHAPTER='b932184c6ce322d26e1402cc6661aa563a8971eff70f37401b0ac4c8c394bf2c'
SHA='cf5b0505558de5d4bcdfda1de5c5a27db0c6660ab1d49dde51c79c943df773ac'


def farewell(root,image,*,candidate=SHA):
    base=f.SOURCE.read_bytes()
    check(r.sha(image)==candidate and image==(root/'test.sfc').read_bytes(),'Unexpected Beech')
    return dict(controller=f.verify_pair(root,base,candidate=candidate),
                branches=f.verify_branches(root,base,candidate=candidate),
                edits=f.verify_edits(root,base,candidate=candidate),routing=f.verify_probes(root,base,image))


def creation(root,image):
    age=portrait.age
    check(r.sha(image) in (SHA,FINAL),'Unexpected setup study')
    (root/'trial').mkdir(parents=True)
    with c.m.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(c.funds.creation_cedar.capture,root/'trial'/key,image,i,driver='sycamore_portrait.lua')
              for i,key in enumerate(age.ROUTES)]
        for job in jobs:
            job.result()
    for i,key in enumerate(age.grove.prompt.ROUTES[:-1]):
        age.grove.profile.seed(root/'trial'/key,image,i)
    age.grove.player_check.battle(root/'trial/abc',image,field=True,english=True,tavern_hold=5850,arrival=True)


def centered(image):
    from . import magnolia_center as titles
    check(r.sha(image)==SHA,'Expected portrait candidate')
    slots=titles.matrix.slots
    base=slots.CART.read_bytes()
    first=slots.apply(base)
    check(r.sha(first)==slots.SHA and first==titles.CART.read_bytes(),'Wrong spell positions')
    rearranged=c.m.s.h.join(image,base,slots.edits(base))
    check(r.sha(titles.apply(first))==titles.SHA,'Unexpected centering')
    return c.m.s.h.join(rearranged,first,titles.edits(first))


FINAL='f495877ef39af5fad64ea5b72325c976c558a249ccaf9f7a74de0e1a2ab7f2a3'
TRIAL=ROOT/'center'


def build():
    chapter,menus=combine(c.build())
    image=centered(menus)
    check(r.sha(chapter)==CHAPTER and r.sha(image)==FINAL,'Unexpected Beech image')
    return image


def spells(root,image):
    from . import magnolia_center as t
    import shutil
    check(r.sha(image)==FINAL,'Unknown spell candidate')
    w=t.matrix.sw
    w.wide.a.art.capture(root,image)
    check(r.sha((t.CONTROL/'start.mss').read_bytes())=='7c1daec67b2c326fa189ad8c4e0e978af52852bcffcbad9768aea3c0b0d72eaa',
          'Unrecognized spell state')
    shutil.copyfile(t.CONTROL/'start.mss',root/'start.mss')
    changed=dict(t.jobs())
    def run(job):
        _,path,script=job
        if path in changed:
            script='magnolia_center.lua'
        w.h.levels.costs.spell_menu.capture(root/path,image,script=script)
    with c.m.ThreadPoolExecutor(3)as pool:
        list(pool.map(run,[job for job in w.jobs()if job[0]=='trial']))
    for mode in t.m.CASES:
        t.m.art.spell_menu.capture(root/mode,image,script='magnolia_slots.lua',tavern_hold=5850,last=12601)


def check_setup(root,image):
    """All setup data must match the measured portrait study, including the eight seeds."""
    from PIL import Image,ImageChops
    age=portrait.age
    sha=r.sha(image)
    check(sha in (FINAL,SHA),'Unexpected setup cartridge')
    parent=portrait.cart()
    result=portrait.verify(portrait.ROOT,parent,portrait.apply(parent))
    count=poses=0
    for i,key in enumerate((*age.ROUTES,'abc')):
        a,b=[folder/'trial'/key for folder in (portrait.ROOT,root)]
        actor=age.grove.prompt.ACTORS[4 if i==9 else 0 if i==10 else min(i,7)]
        check((b/'image.sha256').read_text().strip()==sha,'Wrong setup reference')
        for file in a.iterdir():
            if file.name in ('run.log','image.sha256'):
                continue
            recorded=b/file.name
            expected=file.read_bytes()
            if file.name=='snes9x.json':
                expected=expected.replace(portrait.SHA.encode(),sha.encode())
            if file.suffix=='.png':
                count+=1
            if recorded.read_bytes()==expected:
                continue
            check(file.suffix=='.png','Setup data changed '+key+'/'+file.name)
            left,right=[Image.open(p).convert('RGB')for p in (file,recorded)]
            diff=ImageChops.difference(left,right)
            if file.name in ('step733.png','pose756.png'):
                # Both transitions show the next pointer position one sample sooner.
                box=(48,256,160,294)
                next_frame='step734.png' if key=='Julian' else 'pose760.png'
                expected=Image.open(a/next_frame).convert('RGB').crop(box)
                check(expected.tobytes()==right.crop(box).tobytes(),'Unrecognized Yes/No pointer')
                diff.paste(0,box)
            if file.stem.startswith('walk'):
                check(key=='decline','Unexpected roster animation')
                for box in ((44,170,92,234),(48,300,88,362)):
                    frames={Image.open(p).convert('RGB').crop(box).tobytes()for p in a.glob('walk*.png')}
                    check(len(frames)==3 and right.crop(box).tobytes() in frames,'Unknown roster stance')
                    diff.paste(0,box)
            else:
                if diff.getbbox():
                    age.grove.check_pose(left,right,diff,actor,file.stem)
            check(diff.getbbox() is None,'Changed setup outside actor '+file.name)
            poses+=1
    return dict(result,pictures=count,poses=poses)


def replay_files(reference,trial,expected):
    """Require equal RAM traces, command staging, PPU samples, timing and pictures."""
    from . import magnolia_center as t
    t.matrix.sw.captured(reference,expected)
    t.matrix.sw.captured(trial,FINAL)
    def files(path):
        return {p.name for p in path.iterdir() if p.is_file()
                and (p.suffix in ('.bin','.tsv','.srm') or p.name in ('speech.png','11199-label.png'))}
    names=files(reference)
    check(names==files(trial) and names,'Different recording set '+str(trial))
    t.matrix.sw._match(reference,trial,names)
    return len(names)


def check_spells(root,image):
    from . import magnolia_center as t
    check(r.sha(image)==FINAL,'Wrong Beech spells')
    check((root/'start.mss').read_bytes()==(t.CONTROL/'start.mss').read_bytes(),'Changed spell checkpoint')
    changed=dict(t.jobs())
    count=casts=files=0
    w=t.matrix.sw
    for scene,k,path in t.matrix.paths():
        src,sha=(t.ROOT/'trial',t.SHA) if path in changed else (t.CONTROL,t.BASE)
        files+=replay_files(src/path,root/path,sha)
        # Compare opaque command pixels against the same study. Transparent
        # areas show an animated background as the panel slides into place.
        old,new=src/path,root/path
        if not path:
            w.wide.a.prior(old,new,"Squall",yew=True)
        elif k in w.wide.a.PINS:
            name,cells=("Water of Life",5)if k==0xc0 else w.wide.a.ROWS[k][2:4]
            w.wide.a.command(*(t.m.art.picture(d/'command.png') for d in (old,new)),name,cells)
        else:
            if k in w.SPELLS:
                name,width,cost=w.SPELLS[k]
            else:
                name,_,width,cost=w.wide.ROWS[k]
            start=w.wide.parent.short.yew.MP[scene]
            enabled=start>0 if cost is None else start>=cost
            w.wide._picture(old,new,name,9 if width==10 else width,enabled,False)
        count+=1
        casts+=int(not path or (root/path/'speech.png').is_file())
    for mode in t.m.CASES:
        files+=replay_files(t.matrix.slots.PROOF/'trial'/mode,root/mode,t.BASE)
    return dict(count=count,casts=casts,files=files,slots=len(t.m.CASES),changed=len(changed))


CARTS={'catalpa':(c.ROOT/'funds',c.SHA),'beech':(TRIAL,FINAL)}


def roaming(root,*,capture=False):
    from . import ash_roam as roam
    from unittest.mock import patch
    with patch.object(roam,'CARTS',CARTS):
        if capture:
            with c.m.ThreadPoolExecutor(2)as pool:
                list(pool.map(lambda side:roam.capture(root,(side,7),count=120,split=True),CARTS))
        samples=[roam.samples(root,7,side,count=120,split=True)for side in CARTS]
    pairs=[roam.pair(x,y)for x,y in zip(*samples)]
    return dict(timing=roam.counts(pairs),pairs=pairs)


def camp(root,image,*,candidate=FINAL):
    from . import camp_widths
    check(r.sha(image)==candidate,'Wrong keyboard study')
    baseline=c.ROOT/'funds'
    # Start from the already verified compact lettering with the original ages.
    expected=c.m.s.check_camp(baseline,(baseline/'test.sfc').read_bytes())
    for key in expected['routes']:
        a,b=[q/'camp'/key for q in (baseline,root)]
        check((b/'sha256.txt').read_text().strip()==candidate,'Changed camp candidate')
        def files(folder):
            return {p.name for p in folder.iterdir()if p.suffix in ('.png','.tsv','.json','.z')}
        names=files(a)
        check(names==files(b) and 'profile.png'in names,'Changed camp frames')
        from . import thyme,thyme_names,sage,dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin
        if candidate in (marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA) and key.startswith('monika/'):
            from . import marjoram_checks
            names=names-marjoram_checks.monika(b,build=next(m for m in (marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin) if m.SHA==candidate))
        if candidate==fennel.SHA and key=='ellen/WWWWWWWW':
            from . import fennel_ellen
            names=names-fennel_ellen.verify(b)
        if candidate==fennel.SHA and key.startswith('monika/'):
            from . import fennel_checks
            names=names-fennel_checks.monika(b)
        if candidate==dill.SHA and key.startswith('monika/'):
            from . import dill_weather
            names=names-dill_weather.monika(b)
        if candidate in (thyme.SHA,thyme.TUNED,sage.SHA,dill.SHA,fennel.SHA,marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA) and key.startswith('sarah/'):
            target=b
            if candidate in (sage.SHA,dill.SHA,fennel.SHA,marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA) and key=='sarah/WWWWWWWW':
                from . import sage_timing
                target=sage_timing.wide(b,candidate)
                c.m.wide._match(a,target,{'core.json'})
                names=names-{'core.json'}
            for file in ('trace.tsv','states.z'):
                thyme_names.compare(a,target,file)
            names=names-{'trace.tsv','states.z'}
        c.m.wide._match(a,b,names-{'profile.png'})
        age_panel(a,b,key.split('/')[0],image,candidate=candidate)
    joins=camp_widths.verify(root/'camp/widths',image,candidate=candidate,controls=root/'camp')['gaps']
    check(joins==expected['joins'],'Different joins')
    return dict(screens=sum(v['screens']for v in expected['routes'].values()),joins=joins)


def wallet(root,image):
    f=c.funds
    check(r.sha(image)==FINAL,'Unexpected wallet candidate')
    values=f._verify_mesen((f.ROOT/'before',root/'after'),image)
    f._verify_saves(root,image)
    records=[]
    for i in range(8):
        a,b=[folder/'forest'/str(i) for folder in (c.ROOT/'funds',root)]
        old,new=[f.forest_outcome.record(folder,digest,i) for folder,digest in ((a,c.SHA),(b,FINAL))]
        check(old==new or i==7,'Changed forest trace '+str(i))
        row=f.forest_outcome.compare(old,new,i)
        changed=sorted(name for name in f.item_forest.frames(i,True,None).values()
                       if (a/(name+'.png')).read_bytes()!=(b/(name+'.png')).read_bytes())
        check(changed==(['back','later','roaming'] if i==7 else []),'Changed inventory or battle')
        if i==7:
            check(row['roaming']==14575 and row['control']['transition']==15290
                  and row['trial']['transition'] is None,'Unexpected later encounter')
        records.append(dict(row,changed=changed))
    return dict(values,forest=records)


def capture(root):
    from unittest.mock import patch
    image=build()
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    f.record(root/'palace',f.SOURCE.read_bytes(),image,candidate=FINAL)
    creation(root/'setup',image)
    spells(root/'spells',image)
    c.m.campaign(root/'palace',image,candidate=FINAL)
    c.m.s.save_matrix(root,image)
    c.keyboard(root,image,candidate=FINAL)
    c.party_menus(root,image,candidate=FINAL)
    c.digits(root,image,candidate=FINAL)
    with patch.dict(CARTS,beech=(root,FINAL)):
        roaming(root/'exits',capture=True)


def verify(root):
    from . import story_map,magnolia_center
    from unittest.mock import patch
    image=build()
    check(image==(root/'test.sfc').read_bytes(),'Wrong combined Beech')
    p=root/'palace'
    v=dict(sha256=FINAL,palace=farewell(p,image,candidate=FINAL),setup=check_setup(root/'setup',image),
           spells=check_spells(root/'spells',image),margins=magnolia_center.verify()['summary'],
           menus=c.check_menus(root,image,candidate=FINAL),camp=camp(root,image),wallet=wallet(root,image))
    with patch.dict(CARTS,beech=(root,FINAL)):
        v['exits']=roaming(root/'exits')
    v['safety']=c.m.s.safety(root/'safety',image,audience='farewell')
    v.update(c.m.campaign_results(p,image,candidate=FINAL))
    v['sources']=story_map.write(p,p/'extra',FINAL,'Beech',throne=True,audience='farewell')
    return v


def compact_profiles():
    from . import chestnut,dogwood,hemlock,redwood,sequoia,cinnamon,nutmeg,clove,anise,saffron_trial,basil,thyme,sage,dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin,azalea_run,iris_pilot,lobelia,primrose,rosehip,redbud,verbena,sundew,jonquil,crocus,bluebell,heather,aster,petunia,anemone,nigella,lavatera,flax,calendula,alyssum,carnation,delphinium,periwinkle,dianthus,fuchsia,geranium,tulip,violet,zinnia,daisy,lily,amaranth,acacia,moss,purslane,tamarind,hyssop,bergamot,gentian,cardoon,cassava,cherimoya,pomelo,chamomile
    return (FINAL,chestnut.EXILE,chestnut.FINAL,chestnut.RESTORED,chestnut.GUARD,
            dogwood.SHA,dogwood.TIMED,dogwood.GATE,hemlock.SHA,hemlock.BALANCED,redwood.SHA,sequoia.COMBINED,cinnamon.REPAIR,nutmeg.SHA,clove.SHA,clove.FIRST_FIX,clove.RESTORED,anise.SHA,*saffron_trial.DIGESTS.values(),basil.SHA,thyme.SHA,thyme.TUNED,sage.SHA,dill.SHA,fennel.SHA,marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA,azalea_run.SHA,iris_pilot.SHA,lobelia.SHA,primrose.SHA,rosehip.SHA,redbud.SHA,verbena.SHA,sundew.SHA,jonquil.SHA,crocus.SHA,bluebell.SHA,heather.SHA,aster.SHA,petunia.SHA,anemone.SHA,nigella.SHA,lavatera.SHA,flax.SHA,calendula.SHA,alyssum.SHA,carnation.SHA,delphinium.SHA,periwinkle.SHA,dianthus.SHA,fuchsia.SHA,geranium.SHA,tulip.SHA,violet.SHA,zinnia.SHA,daisy.SHA,lily.SHA,amaranth.SHA,acacia.SHA,moss.SHA,purslane.SHA,tamarind.SHA,hyssop.SHA,bergamot.SHA,gentian.SHA,cardoon.SHA,cassava.SHA,cherimoya.SHA,pomelo.SHA,chamomile.SHA)


def age_panel(a,b,actor,image,*,candidate=FINAL):
    from PIL import Image,ImageChops
    age=portrait.age
    check(candidate in compact_profiles() and r.sha(image)==candidate,'Unknown setup')
    i=age.ROUTES.index(actor.capitalize())
    n=age.ages.AGES[i]
    x,y=[Image.open(q/'profile.png').convert('RGB')for q in (a,b)]
    ink={(u,v)for u in range(32) for v in range(16) if y.getpixel((128+u,31+v))==(8,8,8)}
    check(ink==set(age.ages.layout(image,n)),'Incorrect setup age')
    diff=ImageChops.difference(x,y)
    check(diff.getbbox()==((131 if n>=20 else 133),34,157,44),'Changed age bounds')
    for u,v in ink|{(a,b)for a in range(32)for b in range(16)if x.getpixel((128+a,31+b))==(8,8,8)}:
        diff.putpixel((128+u,31+v),(0,0,0))
    check(diff.getbbox() is None,'Changed non-digit pixels')


def gallery(root,v):
    import os
    from . import magnolia_center as t
    check(r.sha((root/'test.sfc').read_bytes())==v['sha256']==FINAL,'Wrong gallery build')
    def link(path):
        check(path.is_file(),'Missing gallery file '+str(path))
        return os.path.relpath(path,root)
    def frame(path,label):
        return f'<figure><figcaption>{label}</figcaption><img loading="lazy" alt="{label}" src="{link(path)}"></figure>'
    def pair(title,a,b,first='Earlier build',second='Beech'):
        return '<h3>'+title+'</h3><section>'+frame(a,first)+frame(b,second)+'</section>'
    body=['''<!doctype html><html lang=en><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Beech · Battle announcements and Khalid’s farewell</title>
<style>body{margin:auto;max-width:1080px;padding:3vw;background:#0e2024;color:#f5efdf;font:17px/1.55 system-ui}
a,small,figcaption{color:#9bdccc}h1,h2{font:2.25rem Georgia;color:#ffdb99;margin:.65em 0 .25em}
h1{font-size:clamp(2.6rem,7vw,5rem);margin:.2em 0}h2{border-top:1px solid #48656b;padding-top:.7em}
h3{margin-bottom:.25em}p{max-width:78ch}nav{display:flex;gap:1.1em;flex-wrap:wrap}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,355px),1fr));gap:1.2rem}
figure{margin:0}figcaption{margin:.4em 0}img{width:100%;display:block;image-rendering:pixelated}
details{margin:1.2rem 0;padding:1rem;border:1px solid #48656b}summary{cursor:pointer;color:#ffdb99}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; BEECH &nbsp; / &nbsp; PRIVATE EMULATOR CAPTURES</small>
<h1>From battle to farewell</h1>
<nav><a href="#spells">Battle announcements</a><a href="#palace">At the palace</a>
<a href="#creation">Character setup</a><a href="#checks">Tests</a></nav>
<h2 id="spells">The ten-pixel cutoff</h2>
<p>Fourteen spell names moved. The other 28 kept their positions. The numbers below give the left and right margins, measured in pixels. Every exclamation mark has three clear pixels before it.</p>''']
    audit=t.m.audit()
    check(t.selection(audit)=={k:info[-1]for k,info in t.LABELS.items()},'Changed selection')
    changed=[]
    for k in sorted(t.LABELS,key=lambda k:-abs(audit[k]['delta'])):
        path=next(p for p,spell in t.jobs()if spell==k and (root/'spells'/p/'speech.png').exists())
        left,right=t.CONTROL/path,root/'spells'/path
        title=audit[k]['name']
        result=t.geometry(left,right,k,title)
        a,b=result['before'],result['after']
        changed.append(pair(title,left/'speech.png',right/'speech.png',f'Earlier · {a[0]} / {a[1]}',f'Beech · {b[0]} / {b[1]}'))
    body.extend([changed[0],'<details><summary>Show the other 13 adjustments</summary>',*changed[1:],'</details>'])
    body.append(f'<a href="{link(t.ROOT/"index.html")}">See enlarged details and all 28 retained margins</a>')
    body.append('<h3>Other casters and command rows</h3><section>'+
                frame(root/'spells/none/speech.png','Julian · Sunshine · 36 / 31')+
                frame(root/'spells/sarah38/speech.png','Sarah · Squall · assisted cast')+'</section>')
    body.append('''<h2 id="palace">Khalid says goodbye</h2>
<p>Two shared scripts now use Steam’s farewell. The controller route reaches the street on the same frame. Three assisted paths test the shared dialogue from other callers.</p>''')
    for title,name in zip(('The question','Plans for Lance','A request','Lady Monika'),f.NAMES):
        body.append(pair(title,*[root/'palace'/side/(name+'.png')for side in ('control','trial')]))
    body.append(pair('Edited names at the same checkpoint',root/'palace/edit6-I/farewell.png',
                     root/'palace/edit6-WWWWWWWW/farewell.png','One I','Eight W’s'))
    body.append('''<h2 id="creation">Character setup</h2>
<p>Compare Julian’s age beside his name, then HP and LP under the portrait. The right-hand profile still uses its previous layout.</p>''')
    for key,title in (('stars','Age'),('profile','Portrait')):
        body.append(pair(title,portrait.age.ROOT/f'control/Julian/{key}.png',root/f'setup/trial/Julian/{key}.png'))
    counts=v['exits']['timing']
    body.append(f'''<h2 id="checks">Controller and save checks</h2>
<p>All 116 spell cases, 57 casts, eight item routes and 27 save reloads passed. The first fight and item use matched in the forest. In 120 paired exits after the last item, the next fight began earlier in {counts["earlier"]}, later in {counts["later"]}, and outside both recording windows in {counts["neither"]}. These are repeated timings from a single location.</p>
<nav><a href="{link(r.WORK/'story-map/beech/index.html')}">Story tracker</a>
<a href="results.json">Recorded checks</a><a href="{link(c.ROOT/'funds/index.html')}">Previous gallery</a></nav></html>''')
    (root/'index.html').write_text('\n'.join(body))


def stage(image,report):
    import os,tempfile
    from pathlib import Path
    check(r.sha(image)==report['sha256']==report['safety']['routing']['sha256']==FINAL
          and report['safety']['saves']['reloads']==27 and report['safety']['routing']['audience_marks']==318
          and report['spells']['count']==116 and report['spells']['casts']==57
          and report['margins']['distinct']==14 and len(report['items'])==8 and len(report['palace']['edits'])==18
          and report['sources']['records']==270 and report['exits']['timing']['pairs']==120,
          'Incomplete Beech checks')
    out=r.WORK/'beech-hardware/RS3-Beech-ExHiROM.sfc'
    out.parent.mkdir(exist_ok=True)
    if not out.exists():
        with tempfile.TemporaryDirectory(dir=out.parent)as tmp:
            copy=Path(tmp)/out.name
            copy.write_bytes(image)
            check(copy.read_bytes()==image,'Changed bytes')
            os.link(copy,out)
    check(out.read_bytes()==image,'Conflicting Beech file')
    return out


if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    task=parser.add_mutually_exclusive_group(required=True)
    task.add_argument('--capture',type=Path)
    task.add_argument('--recheck',type=Path)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    directory=(args.capture or args.recheck).resolve()
    if args.capture:
        capture(directory)
    results=verify(directory)
    (directory/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    gallery(directory,results)
    if args.stage:
        print(stage((directory/'test.sfc').read_bytes(),results))
