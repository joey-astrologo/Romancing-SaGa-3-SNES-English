"""Regression comparisons for Thyme, with separate kitchen controller schedules."""
from unittest.mock import patch
from . import thyme as t, thyme_names, thyme_aligned, basil_checks as prev
from .remaster import check

b,r,k,seq=t.b,t.r,t.k,prev.seq


def journey(path=t.FINAL):
    folder=path/'route'
    prev.route.recording(folder,t.digest(path),t.SHOTS)
    baseline=b.FINAL/'route'
    check(r.sha((baseline/'field.tsv').read_bytes())==b.TRACE and
          r.sha((folder/'field.tsv').read_bytes())==(t.TUNED_TRACE if path==t.ALIGNED else t.TRACE),'Unexpected recording')
    keys=k.tape()
    check(r.sha(keys)=='1dbfe6c364aa052d2d1a7269eb259300c202a3e9b86deda122ed310c16ef7211','Unknown inputs')
    wins,money,buttons=[],[],[]
    pauses=dict(zip(k.EN,k.event(b.read())['pauses']))
    with open(baseline/'field.tsv')as before,open(folder/'field.tsv')as after:
        for tick,key in enumerate(keys):
            x,y=next(before).split(),next(after).split()
            check(len(y)==15 and int(y[0])==tick and int(y[14])==key and
                  x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],f'Changed field or party at {tick}')
            if x[14]!=y[14]:
                buttons.append(tick)
            if x[5:7]+x[8:9]!=y[5:7]+y[8:9]:
                check(y[1]=='84B' and 6494<=tick<7176,'Unexpected event change')
            if tick in pauses:
                check(y[5:9]==[f'{pauses[tick]:06X}','86ED','1','0'],'Missed kitchen pause')
            if tick in b.road.RAM:
                raw=(folder/f'w{tick}.bin').read_bytes()
                check(len(raw)==131072 and r.sha(raw)==y[13] and
                      r.sha(raw[0xf000:0xf500])==y[12],'Stale party state')
                if tick in b.road.t.RAM:
                    b.road.t.check_ram(tick,raw)
            if tick>=36999:
                if y[1]=='B45':
                    wins.append(tick)
                if not money or money[-1][1]!=int(y[11]):
                    money.append((tick,int(y[11])))
        check(not before.read()and not after.read()and y[1:5]==['531','000','216','168'],'Wrong end of inn quest')
    check(tuple(wins)==b.road.t.RESULTS and tuple(money)==b.road.t.PURSE and
          buttons==[i+j for i in (6929,6939,6959,7035,7049,7060,7079,7085,7139)for j in range(4)],
          'Changed advances, victories or purse')
    for frame in b.SHOTS:
        name=f't{frame}.png'
        check((folder/name).read_bytes()==(baseline/name).read_bytes(),'Changed previous picture '+name)
    check(b.sinon.ink(folder)==33,'Grandfather lettering')
    return dict(sha256=t.digest(path),frames=len(keys),wins=wins,money=money,buttons=buttons,
                stills=len(b.SHOTS),samples=len(b.road.RAM))


def tracker(root=t.FINAL):
    from . import story_map
    return story_map.write(root,root/'extra',t.digest(root),'Thyme',throne=True,audience='thyme',palace=root/'palace')


def markers(*,expected_high=703):
    module=seq.port.p.x
    native=module.markers
    def all_markers(image):
        low=native(image)
        high=[start+i*8+j for start,mask,size in ((b.s.castle.VISIT,b.s.castle.MASK,384),
              (b.sinon.START,0x5d3210,288),(k.START,k.MASK,(k.END-k.START)//8))
              for i,v in enumerate(image[mask:mask+size]) for j in range(8)if v&(1<<j)]
        check(len(low)==3252 and len(high)==expected_high,'Wrong marker count')
        return sorted(low+high)
    return patch.object(module,'markers',all_markers)


def reunion(root,left,right):
    control=(root/'no_battle.sfc').read_bytes()
    if root==t.ALIGNED:
        check(b.q.a.join(control,b.read(),thyme_aligned.edits(b.read()))==t.read(root),'Mixed battle control')
    else:
        t.battle.pair_images(control,t.read(root))
    for key,img,record in [('control',control,left),('trial',t.read(root),right)]:
        full=root/'combat'/key/'khalid'
        check((full/'sha256.txt').read_text().strip()==r.sha(img) and
              (full/'field.tsv').read_bytes().startswith((record/'field.tsv').read_bytes()),
              'Different Khalid campaigns')
    before,after=[(folder/'field.tsv').read_text().splitlines() for folder in (left,right)]
    diff=[]
    for x,y in zip(before,after):
        if x!=y:
            u,v=x.split(),y.split()
            check(len(u)==len(v)==14 and u[:12]+u[13:]==v[:12]+v[13:],'Changed palace gameplay')
            diff.append(int(u[0]))
    check(len(before)==len(after)==11734 and diff==list(range(57594,57787)),
          'Unexpected battle memory interval')


def town(path=t.FINAL):
    return town_on(path,t.read(path),t.digest(path),t.scenes)


def town_on(path,image,candidate,scenes,*,expected_high=703):
    info=scenes(seq.redwood.h.myules.first.SOURCE.read_bytes())
    with markers(expected_high=expected_high):
        result=seq.town_checks_on(path,image,candidate,info)
    for category,group in [('rooms',prev.old.earlier.n.rooms.MODES),('clue',prev.old.earlier.n.clue.MODES)]:
        for name in group:
            src,dest=[folder/category/'edit'/name for folder in (b.FINAL,path)]
            def files(d):
                return {p.name for p in d.iterdir() if p.suffix in ('.bin','.tsv','.png','.json')}
            check((src/'sha256.txt').read_text().strip()==b.SHA and
                  (dest/'sha256.txt').read_text().strip()==candidate and 'field.tsv' in files(src) and
                  files(src)==files(dest) and all((src/f).read_bytes()==(dest/f).read_bytes()for f in files(src)),
                  'Changed jewel or inn evidence '+name)
        result[category]=len(group)
    return result


def palace(path=t.FINAL):
    return palace_on(path,t.digest(path),t.scenes)


def palace_on(path,candidate,scenes,*,expected_high=703):
    def combat(_,folder):
        for dest,want in [(path/'combat/trial/khalid',candidate)]:
            check((dest/'sha256.txt').read_text().strip()==want and
                  all((folder/n).read_bytes()==(dest/n).read_bytes() for n in ('boss.z','boss.tsv','field.tsv')),
                  'Changed palace battle')
    info=scenes(seq.redwood.h.myules.first.SOURCE.read_bytes())
    with markers(expected_high=expected_high):
        return seq.redwood.h.palace(path,candidate=candidate,scenes=lambda base:info,compare_battle=combat)


def funds(path=t.FINAL):
    return funds_on(path,t.read(path),t.digest(path))


def funds_on(path,trial,candidate,*,beam_check=None):
    from . import sycamore_digits as digits
    check(r.sha(trial)==candidate,'Wrong wallet ROM')
    result=digits._verify_mesen((digits.ROOT/'before',path/'after'),trial,torch=True,beam_check=beam_check)
    digits._verify_saves(path,trial)
    for i in range(8):
        for side,sha in ((path,candidate),(b.FINAL,b.SHA)):
            check((side/'forest'/str(i)/'image.sha256').read_text().strip()==sha,'Mixed forest trials')
        prev.old.saffron_forest.paired_files(b.FINAL/'forest'/str(i),path/'forest'/str(i))
    return dict(result,forest=8)


def exits(path=t.FINAL):
    return exits_on(path,t.digest(path),'thyme-aligned' if path==t.ALIGNED else 'thyme')


def exits_on(path,candidate,profile):
    from . import ash_roam as roam
    profiles={'basil':(b.FINAL,b.SHA),profile:(path,candidate)}
    result={}
    with patch.dict(roam.CARTS,profiles):
        for i in (0,5,6):
            left,right=[roam.samples(src/'exits',i,key,count=120,split=True) for key,(src,_) in profiles.items()]
            check(len(left)==len(right)==120 and left==right,'Changed forest exits since Basil')
            result[i]=roam.counts([roam.pair(a,z) for a,z in zip(left,right)])
    return result


def campaign(root=t.FINAL):
    return campaign_on(root,t.read(root),t.digest(root))


def campaign_on(root,image,candidate):
    check(r.sha(image)==candidate,'Wrong campaign ROM')
    game=prev.old.earlier.game
    result=game.m.campaign_results(root,image,candidate=candidate)
    result.update(menus=seq.panels(root,image,candidate=candidate),
                  keyboard=game.b.camp(root/'keyboard',image,candidate=candidate),
                  pub=seq.redwood.pub(root,candidate=candidate))
    return result


LIGHT={'none':11,'assisted/cb':9,'assisted/b9':9}


TUNED_LIGHT={'none':56,'assisted/cb':9,'assisted/b9':9}


def record_lighting(path=t.FINAL,keys=None):
    import shutil
    from . import chestnut_spells as spells
    from concurrent.futures import ThreadPoolExecutor
    if keys is None:
        keys=TUNED_LIGHT if path==t.ALIGNED else LIGHT
    isolated=(thyme_aligned if path==t.ALIGNED else t.battle).apply(b.read())
    for label in ('plain','isolated'):
        folder=path/'light-check'/label
        folder.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(spells.REFERENCE/'start.mss',folder/'start.mss')
    def capture(pair):
        key,script=pair
        for label,image in [('plain',(path/'no_battle.sfc').read_bytes()),('isolated',isolated)]:
            extra=dict(tavern_hold=5850,last=12601)if key=='none' else {}
            spells.titles.m.art.spell_menu.capture(path/'light-check'/label/key,image,script=script,**extra)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,[v for v in spells.jobs()if v[0]in keys]))


def spells(path=t.FINAL):
    from . import chestnut_spells as casting,hemlock_preview
    trial=casting.verify(path/'spells',candidate=t.digest(path))
    folders=lambda d:{v.parent.relative_to(d/'spells').as_posix()for v in (d/'spells').rglob('light.tsv')}
    keys=folders(path)
    check(len(keys)==80 and keys==folders(b.FINAL),'Missing brightness data')
    changes={}
    for key in keys:
        old,new=(d/'spells'/key/'light.tsv'for d in (b.FINAL,path))
        _,diff=casting.blanking(old,new)
        if not diff:
            continue
        changes[key]=len(diff)
        for label,source,sha in [('plain',old,r.sha((path/'no_battle.sfc').read_bytes())),
                                 ('isolated',new,thyme_aligned.ONLY if path==t.ALIGNED else t.battle.SHA)]:
            control=path/'light-check'/label/key
            casting.w.captured(control,sha)
            check(source.read_bytes()==(control/'light.tsv').read_bytes(),'Isolated lighting differs')
    check(changes==(TUNED_LIGHT if path==t.ALIGNED else LIGHT),'Unexplained lighting shift')
    return dict(spells=trial['summary'],margins=hemlock_preview.margins(trial),lighting=changes)


def verify(path=t.ALIGNED):
    """Verify the combined cartridge against the recorded controls before staging."""
    from . import sequoia_formations, sycamore, saffron_imports, thyme_julian
    check(path==t.ALIGNED,'Only stage the corrected dispatcher')
    image=t.read(path)
    copies=t.images(aligned=True)
    check(all((path/(key+'.sfc')).read_bytes()==data for key,data in copies.items()),'Wrong Thyme controls')
    report=dict(sha256=t.TUNED,journey=journey(path),names=thyme_names.verify(path),
                castle=t.castle.verify(path/'castle',copies['no_castle'],image),
                town=town(path),palace=palace(path),wallet=funds(path),exits=exits(path))
    report['sources']=tracker(path)
    report.update(campaign(path))
    report['julian']=thyme_julian.compare(b.FINAL/'routes/julian',path/'routes/julian','states.z')
    report.update(spells(path))
    report['equipment']=t.menu.verify(path/'equipment',copies['no_menu'],image,closer=t.CLOSER)
    report['battle']=thyme_aligned.verify(path/'combat',copies['no_battle'],image)
    report['formation']=sequoia_formations.verify(path/'formation',image,compact=True,thyme=True)
    report['safety']=sycamore.safety(path/'safety',image,audience='thyme')
    report['batteries']=saffron_imports.verify(path,t.TUNED)
    return report
