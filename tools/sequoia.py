"""Compare the first combined Skills, Formation and battle changes after Redwood."""
from . import redwood_actions as actions, redwood_formation as forms
from . import inn_party as party
from .remaster import check

skills=forms.skill
redwood=skills.redwood
r=redwood.r
ROOT=r.WORK/'sequoia/first'


def pair():
    base=actions.CART.read_bytes()
    check(r.sha(base)==redwood.SHA,'Expected Redwood')
    menus=forms.apply(skills.apply(base))
    check(r.sha(menus)==forms.SHA,'Different Formation repair')
    trial=redwood.yew.join(menus,base,actions.edits(base))
    actions.pair_images(menus,trial)
    return menus,trial


SHA='862a9114843ef465e9ef3b378d140b096eb5d253ba6c1d2b2c4027650a8b6420'


def record_menus(root=ROOT):
    menus,trial=pair()
    base=actions.CART.read_bytes()
    check(r.sha(trial)==SHA,'Wrong Sequoia build')
    for mode in forms.INTERRUPTS:
        forms.capture(root/'formation'/mode/'trial',trial)
    skills.skill._replay(root/'skills',base,trial)


inn=party.inn
funds=inn.m.fare
port=inn.port
FINAL=ROOT.parent/'combined'


def combine():
    base=actions.CART.read_bytes()
    menus,game=pair()
    check(r.sha(game)==SHA,'Changed initial trial')
    add=redwood.h.myules.catalpa.add_scene
    ticket,raw=add(game,base,port)
    refusal,raw=add(ticket,raw,funds)
    hotel=inn.build(raw)
    check(r.sha(hotel)==inn.VERSIONS['wide'],'Wrong quote layout')
    edits=[(inn.SLOT,hotel[inn.SLOT:inn.SLOT+5]),(inn.START,hotel[inn.START:0x532400]),
           (inn.MARK,hotel[inn.MARK:inn.MARK+48])]
    join=redwood.yew.join
    trial=join(refusal,raw,edits)
    reverse=join(hotel,skills.skill.source(),skills.skill.edits(skills.skill.source()))
    reverse=join(reverse,skills.apply(base),forms.edits(skills.apply(base)))
    check(join(reverse,base,actions.edits(base))==trial and join(raw,raw,edits)==hotel,
          'Overlay collision')
    return trial


def record_town(root,image,*,probes=True):
    from concurrent.futures import ThreadPoolExecutor
    def boats():
        folder=root/'port'
        for mode in (*port.MODES,*(f'tap{t}' for t in port.TAPS)):
            port.capture(folder/mode,image,mode,None if mode=='0'else folder/'0/entry.bin')
        for i in range(8):
            for short in (0,1):
                funds.capture(root/'funds'/f'{i}-{short}',image,i,short,folder/'0/entry.bin')
    def rooms(path,modes,module):
        for mode in modes:
            args=[] if mode=='cold' else [str((path/'cold/entry.bin').resolve())]
            party.pub.h._capture(path/mode,image,r.sha(image),mode,*args,module=module)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(boats),pool.submit(rooms,root/'party',party.MODES,'tools.inn_party'),
              pool.submit(rooms,root/'inn',inn.MODES,'tools.myules_inn')]
        if probes:
            jobs.append(pool.submit(port.p.probes,root,image))
        for job in jobs:
            job.result()


COMBINED='4922b7f10b50c5b0bf0e65d78e396dc2ddb394a47a1477ab825941644b8bc074'


def checked(root=FINAL):
    image=combine()
    check(r.sha(image)==COMBINED and (root/'test.sfc').read_bytes()==image,'Unexpected Sequoia cartridge')
    return image


def minus_skills(image):
    compact=skills.skill.source()
    changes=skills.skill.edits(compact)
    original=actions.CART.read_bytes()
    check(all(image[p:p+len(data)]==data and original[p:p+len(data)]==compact[p:p+len(data)]
              for p,data in changes),'Unexpected Skills bytes')
    join=redwood.yew.join
    before=join(image,image,[(p,compact[p:p+len(data)]) for p,data in changes])
    check(join(before,compact,changes)==image,'Skills control mismatch')
    return before


def record_menus_final(root=FINAL):
    image=checked(root)
    before=minus_skills(image)
    skills.skill._replay(root/'skills',before,image)
    for mode in forms.INTERRUPTS:
        forms.capture(root/'formation'/mode/'trial',image)


def record_previous(root=FINAL):
    return record_previous_on(root,checked(root),COMBINED)


def record_previous_on(root,image,digest):
    check(r.sha(image)==digest,'Unexpected cartridge')
    from concurrent.futures import ThreadPoolExecutor
    g=redwood.h.g
    def opening():
        g.m.campaign(root,image,candidate=digest)
        g.b.c.keyboard(root/'keyboard',image,candidate=digest)
    def town():
        pub=party.pub
        folder=root/'town/pub'
        pub.capture(folder/'cold',image)
        for mode in ('other','cancel',*pub.PULSES):
            pub.capture(folder/str(mode),image,mode,folder/'cold/entry.bin')
        redwood.h.palace_capture(root,candidate=digest)
        g.b.c.digits(root,image,candidate=digest)
        g.m.s.menus(root,image,candidate=digest)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(fn) for fn in (opening,town)]
        for job in jobs:
            job.result()


def scenes(base):
    town=redwood.scenes(base)
    for part,source,size in [(port,port.SOURCE,50),(funds,funds.SOURCE,8),(inn,inn.SOURCE,44)]:
        more=part.compile_event(source.read_bytes())
        marks=set(more['marks'])
        check(len(marks)==size and marks.isdisjoint(town['bits']) and
              set(more['bits'])==set(town['bits'])|marks and town['events'].keys().isdisjoint(more['events'])
              and all(any(lo<=a<hi for lo,hi in more['events'].values()) for a in marks),'Town overlap')
        town['bits']=more['bits']
        town['events'].update(more['events'])
        town['marks'].extend(more['marks'])
    check(len(town['bits'])==2540 and len(town['events'])==42,'Missing Sequoia events')
    return town


def ledger():
    lines={n:0x4f6 for n in port.LINES if n not in (17815,63644,64869)}
    lines.update({17815:0x8cd,64869:0x51e,18441:0x884})
    lines.update({n:0x882 for n in inn.source()})
    check(len(lines)==16,'Incomplete Sequoia ledger')
    return lines


def town_checks(root=FINAL):
    image=checked(root)
    info=scenes(redwood.h.myules.first.SOURCE.read_bytes())
    return town_checks_on(root,image,COMBINED,info)


def town_checks_on(root,image,candidate,info):
    from unittest.mock import patch
    check(r.sha(image)==candidate,'Wrong town cartridge')
    with patch.object(port.p,'compile_event',return_value=info):
        probes=port.p.verify_probes(root,port.SOURCE.read_bytes(),image)
    def replay(folder,control):
        files=lambda d:{x.name for x in d.iterdir() if x.suffix in ('.png','.tsv','.json','.bin')}
        names=files(control)
        check('field.tsv' in names and names==files(folder) and
              all((folder/n).read_bytes()==(control/n).read_bytes() for n in names),
              'Changed replay '+str(folder))
    samples={}
    for group,control,modes,read in [('inn',inn.EVIDENCE/'wide',inn.MODES,inn.read),
           ('party',party.ROOT/'wide',party.MODES,lambda *args:party.read(*args)[0]),
           ('port',port.ROOT/'paired/edit',(*port.MODES,*(f'tap{t}' for t in port.TAPS)),port.read)]:
        total=0
        for mode in modes:
            folder=root/group/mode
            rows=read(folder,candidate,mode)
            if group=='port' and mode=='poor':
                old=control/mode
                prior=port.read(old,port.SHA,mode)
                check(all(x[:5]+x[7:12]+x[13:]==y[:5]+y[7:12]+y[13:] for x,y in zip(prior,rows))
                      and (folder/'t25935.png').read_bytes()==(root/'funds/6-1/t25935.png').read_bytes(),
                      'Changed Vanguard refusal')
                for tick in port.shots(mode):
                    if tick!=25935:
                        file=f't{tick}.png'
                        check((folder/file).read_bytes()==(old/file).read_bytes(),'Changed port scene')
            else:
                replay(folder,control/mode)
            total+=len(rows)
        samples[group]=total
    total=0
    for i in range(8):
        for short in (0,1):
            name=f'{i}-{short}'
            path=root/'funds'/name
            total+=len(funds.read(path,candidate,i,short))
            replay(path,funds.MATRIX/'trial'/name)
    samples['funds']=total
    def fares(folder):
        return {p:v for p,v in port.fare_ink(folder/'0/t25785.png').items() if p[0]>=140}
    column=fares(root/'port')
    check(len(column)==1116 and column==fares(port.ROOT/'paired/base'),'Changed fare column')
    return dict(routing=probes,frames=samples,prices=list(port.FARES),aligned=len(column))


def record_battles(root=FINAL):
    image=checked(root)
    actions.observe(root/'khalid',image)
    for hero,text in actions.CAMP:
        actions.k.route(root,image,hero,text)


def tracker(root=FINAL):
    from . import story_map
    return story_map.write(root,root/'extra',COMBINED,'Sequoia',throne=True,
                           audience='sequoia',palace=root/'palace')


def menus(root,image):
    result=skills.skill._verify(root/'skills',minus_skills(image),image)
    base=forms.ROOT/'balanced'
    formation=forms.verify(base)
    for mode in forms.INTERRUPTS:
        left,right=[d/mode/'trial' for d in (base,root/'formation')]
        check((right/'sha256.txt').read_text().strip()==COMBINED,'Wrong formation image')
        def files(d):
            return {p.name for p in d.iterdir() if p.suffix in ('.vram','.bin','.party','.dp','.srm','.tsv')}
        names=files(left)
        check(names==files(right) and 'trace.tsv' in names and all(
            (left/f).read_bytes()==(right/f).read_bytes() for f in names|{'1380.png','1620.png','2100.png'}),
            'Different formation state')
    return dict(skills=result,formation=formation)


def battles(root,image):
    compare=ROOT/'battle/trial'
    previous=actions.verify(ROOT/'battle',*pair())
    def same(a,b):
        def files(d):
            return {p.name for p in d.iterdir() if p.suffix in ('.png','.tsv','.z','.json','.bin')}
        names=files(a)
        check(names==files(b) and 'core.json' in names and all(
            (a/f).read_bytes()==(b/f).read_bytes() for f in names),'Changed battle '+str(b))
    same(compare/'khalid',root/'khalid')
    check((root/'khalid/sha256.txt').read_text().strip()==COMBINED,'Wrong Khalid')
    for hero,text in actions.CAMP:
        path=root/'camp'/hero/text
        check((path/'test.sfc').read_bytes()==image,'Wrong forest image')
        same(compare/'camp'/hero/text,path)
    def boss(_,path):
        same(compare/'palace',path)
    palace=redwood.h.palace(root,candidate=COMBINED,scenes=scenes,compare_battle=boss)
    return dict(panels=previous['panels'],routes=previous['routes'],khalid=previous['khalid'],palace=palace)


def dispatch(root=FINAL):
    return dispatch_on(root,checked(root),COMBINED)


def dispatch_on(root,image,digest):
    check(r.sha(image)==digest,'Unexpected cartridge')
    from concurrent.futures import ThreadPoolExecutor
    levels=redwood.h.g.m.s.h.levels
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(levels.costs.spell_menu.capture,root/'aligned'/mode/'trial',image,
                     script='sequoia_menu.lua',last=end,tavern_hold=5850,arrival_hold=8430)
              for mode,end in levels.MODES.items()]
        for job in jobs:
            job.result()


def menu_logs(src,dst,mode,lines,*,candidate=COMBINED):
    observed=dst.parents[2]/'aligned'/mode/'trial'
    check((observed/'sha256.txt').read_text().strip()==candidate,'Wrong dispatch cartridge')
    def names(d):
        return {p.name for p in d.iterdir() if p.suffix in ('.tsv','.vram','.party','.oam')
                and p.name!='dispatch.tsv'}
    check(names(dst)==names(observed) and all((dst/n).read_bytes()==(observed/n).read_bytes()
          for n in names(dst)),'Changed instrumented run')
    draw=(src/'draw.tsv').read_text().splitlines()
    live=(observed/'dispatch.tsv').read_text().splitlines()
    anchors=[s for s in live if ' 5DFC00 ' in s]
    check(anchors and anchors==[s for s in (dst/'draw.tsv').read_text().splitlines() if ' 5DFC00 ' in s],'Misaligned observer')
    live=[s for s in live if ' 5DFC00 ' not in s]
    if mode=='skills':
        # The entry upload leaves its length in the inactive secondary request.
        rows=[i for i,s in enumerate(draw) if s.startswith('14463 ') and s.endswith('00FF 0000')]
        check(len(rows)==2,'Missing Skills setup')
        for i in rows:
            draw[i]=draw[i][:-9]+'3BFF 06C0'
        check(lines.count((14462,244,15))==1,'Wrong Skills timing reference')
        lines[lines.index((14462,244,15))]=(14462,255,15)
        check(live==['14462 5DA279 01 04 03 15FF 06C0 3BB0 06C0'],'Unexpected refresh transfer')
    else:
        # Non-cost help requests already have their length in A and resume at CMP.
        pages=[s for s in draw if ' 5DFCB0 ' in s]
        check([int(x.split()[0])for x in pages]==[14891,15011,15251,15371,15611,15731]
              and live==[s.replace(' 5DFCB0 ',' 5DFCB3 ') for s in pages],'Help page timing')
        draw=[s for s in draw if s not in pages]
    check(draw==(dst/'draw.tsv').read_text().splitlines(),'Unexpected menu dispatch')
    return lines


def panels(root,image,*,candidate=COMBINED):
    from functools import partial
    menu=redwood.h.g.m.s.selector
    return {mode:menu.verify_menu(root/'menus',image,mode,candidate=candidate,
                                  funds=True,dispatch=partial(menu_logs,candidate=candidate)) for mode in menu.h.levels.MODES}


def verify(root=FINAL):
    from concurrent.futures import ThreadPoolExecutor
    from . import chestnut_spells as spells, hemlock_preview
    image=checked(root)
    g=redwood.h.g
    with ThreadPoolExecutor(3) as pool:
        safety=pool.submit(g.m.s.safety,root/'safety',image,audience='sequoia')
        story=pool.submit(tracker,root)
        town=pool.submit(town_checks,root)
        v=spells.verify(root/'spells',candidate=COMBINED)
        check(v['brightness']==spells.PHASES[redwood.SHA],'Spell timing changed')
        results=dict(sha256=COMBINED,spells=v['summary'],margins=hemlock_preview.margins(v),
                 menus=panels(root,image),keyboard=g.b.camp(root/'keyboard',image,candidate=COMBINED),
                 wallet=g.wallet(root,image,candidate=COMBINED),pub=redwood.pub(root,candidate=COMBINED),
                 exits=redwood.h.exits(root=root,candidate=COMBINED,label='sequoia'),
                 batteries=redwood.batteries(root,candidate=COMBINED),battle=battles(root,image),
                 repairs=menus(root,image),town=town.result(),sources=story.result(),safety=safety.result())
        results.update(g.m.campaign_results(root,image,candidate=COMBINED))
    return results
