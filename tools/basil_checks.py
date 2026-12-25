"""Verify the Basil image, including the two routes into the count's room."""
from collections import Counter
from unittest.mock import patch
from . import basil as b, saffron_checks as old, saffron_castle as route
from .remaster import check

q,s,r,c,p,seq=b.q,b.s,b.r,b.castle,b.sinon,old.seq
reference=q.TIMED/'A'


def journey(path=b.FINAL,*,combined=True):
    folder=path/('route' if combined else 'journey')
    digest=b.SHA if combined else c.SHA
    frames=b.SHOTS if combined else s.SHOTS+s.castle.VISIT_PAGES+s.PIDONA
    route.recording(folder,digest,frames)
    baseline=reference/'journey'
    check(r.sha((baseline/'field.tsv').read_bytes())==q.TRACES['A'] and
          r.sha((folder/'field.tsv').read_bytes())==(b.TRACE if combined else c.TRACE),
          'Changed controller traces')
    mode='english' if combined else 'original'
    keys=p.tape(mode)
    check(r.sha(keys)==p.TIMES[mode],'Unexpected input')
    wins,money,buttons=[],[],[]
    shifts=Counter()
    with open(baseline/'field.tsv')as before,open(folder/'field.tsv')as after:
        for tick,key in enumerate(keys):
            x,y=next(before).split(),next(after).split()
            check(len(y)==15 and int(y[0])==tick and int(y[14])==key and
                  x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],f'Changed field or party at {tick}')
            if x[14]!=y[14]:
                buttons.append(tick)
            if x[5:7]+x[8:9]!=y[5:7]+y[8:9]:
                shifts[y[1]]+=1
            if tick in s.road.RAM:
                raw=(folder/f'w{tick}.bin').read_bytes()
                check(len(raw)==131072 and r.sha(raw)==y[13] and
                      r.sha(raw[0xf000:0xf500])==y[12],'Stale party state')
                if tick in s.t.RAM:
                    s.t.check_ram(tick,raw)
            if tick>=36999:
                if y[1]=='B45':
                    wins.append(tick)
                if not money or money[-1][1]!=int(y[11]):
                    money.append((tick,int(y[11])))
        check(not before.read() and not after.read() and y[1:5]==['531','000','216','168'],
              'Wrong end of inn quest')
    check(tuple(wins)==s.t.RESULTS and tuple(money)==s.t.PURSE and
          buttons==([i+j for i in (113323,113339,113347)for j in range(3)] if combined else []),
          'Changed advances, victories or purse')
    check(shifts==dict({'4DF':15,'4E1':5653,'4E2':330},**({'B5E':2499} if combined else {})),
          'Unrelated event cursor')
    for frame in s.SHOTS+s.castle.VISIT_PAGES+s.PIDONA:
        name=f't{frame}.png'
        check((folder/name).read_bytes()==(baseline/name).read_bytes(),'Changed route picture '+name)
    if combined:
        check(p.ink(folder)==33,'Grandfather lettering')
    return dict(sha256=digest,frames=len(keys),wins=wins,money=money,buttons=buttons,
                cursors=shifts,stills=len(set(s.SHOTS+s.castle.VISIT_PAGES+s.PIDONA)),samples=len(s.road.RAM))


def names(root=b.FINAL):
    info=p.event(c.timed())
    counts={}
    for name in ('Luna',*p.EDITS):
        data=root/'names'/name
        trace=p.rows(data,b.SHA,'english',114405)
        p.live(info,trace,name)
        counts[name]=p.ink(data,name)
        if name=='Luna':
            for tick in p.EN:
                check((data/f't{tick}.png').read_bytes()==(root/f'route/t{tick}.png').read_bytes(),
                      'Restarted page differs')
    return counts


def tracker(root=b.FINAL):
    from . import story_map
    return story_map.write(root,root/'extra',b.SHA,'Basil',throne=True,audience='basil',palace=root/'palace')


def markers():
    module=seq.port.p.x
    native=module.markers
    def all_markers(image):
        low=native(image)
        high=[start+i*8+j for start,mask,size in ((s.castle.VISIT,s.castle.MASK,384),
              (p.START,0x5d3210,288)) for i,v in enumerate(image[mask:mask+size])
              for j in range(8) if v&(1<<j)]
        check(len(low)==3199 and len(high)==567,'Wrong Basil marker count')
        return low+high
    return patch.object(module,'markers',all_markers)


def town(path=b.FINAL):
    image=b.read(path)
    info=b.scenes(seq.redwood.h.myules.first.SOURCE.read_bytes())
    with markers():
        result=seq.town_checks_on(path,image,b.SHA,info)
    for category,group in [('rooms',old.earlier.n.rooms.MODES),('clue',old.earlier.n.clue.MODES)]:
        for name in group:
            src,dest=[folder/category/'edit'/name for folder in (reference,path)]
            def files(d):
                return {p.name for p in d.iterdir() if p.suffix in ('.bin','.tsv','.png','.json')}
            check((src/'sha256.txt').read_text().strip()==q.DIGESTS['A'] and
                  (dest/'sha256.txt').read_text().strip()==b.SHA and 'field.tsv' in files(src) and
                  files(src)==files(dest) and all((src/f).read_bytes()==(dest/f).read_bytes()for f in files(src)),
                  'Changed jewel or inn evidence '+name)
        result[category]=len(group)
    return result


def palace(path=b.FINAL):
    def combat(_,folder):
        for dest,want in [(reference/'palace/trial',q.DIGESTS['A']),(path/'combat/trial/khalid',b.SHA)]:
            check((dest/'sha256.txt').read_text().strip()==want and
                  all((folder/n).read_bytes()==(dest/n).read_bytes() for n in ('boss.z','boss.tsv','field.tsv')),
                  'Changed palace battle')
    info=b.scenes(seq.redwood.h.myules.first.SOURCE.read_bytes())
    with markers():
        return seq.redwood.h.palace(path,candidate=b.SHA,scenes=lambda base:info,compare_battle=combat)


def funds(path=b.FINAL):
    from . import sycamore_digits as digits
    trial=b.read(path)
    result=digits._verify_mesen((digits.ROOT/'before',path/'after'),trial,torch=True)
    digits._verify_saves(path,trial)
    for i in range(8):
        for side,sha in ((path,b.SHA),(reference,q.DIGESTS['A'])):
            check((side/'forest'/str(i)/'image.sha256').read_text().strip()==sha,'Mixed forest trials')
        old.saffron_forest.paired_files(reference/'forest'/str(i),path/'forest'/str(i))
    return dict(result,forest=8)


def exits(path=b.FINAL):
    from . import ash_roam as roam
    profiles={'saffron-A':(reference,q.DIGESTS['A']),'basil':(path,b.SHA)}
    result={}
    with patch.dict(roam.CARTS,profiles):
        for i in (0,5,6):
            left,right=[roam.samples(src/'exits',i,key,count=120,split=True) for key,(src,_) in profiles.items()]
            check(len(left)==len(right)==120 and left==right,'Changed forest exits since Saffron')
            result[i]=roam.counts([roam.pair(a,z) for a,z in zip(left,right)])
    return result


def campaign(root=b.FINAL):
    image=b.read(root)
    game=old.earlier.game
    result=game.m.campaign_results(root,image,candidate=b.SHA)
    result.update(menus=seq.panels(root,image,candidate=b.SHA),
                  keyboard=game.b.camp(root/'keyboard',image,candidate=b.SHA),
                  pub=seq.redwood.pub(root,candidate=b.SHA))
    return result


def verify(path=b.FINAL):
    from . import sycamore,saffron_imports,sequoia_formations
    image=b.read(path)
    copies=b.images()
    check(all((path/(key+'.sfc')).read_bytes()==data for key,data in copies.items()),'Wrong Basil controls')
    info=dict(sha256=b.SHA,journey=journey(path),castle=journey(c.TIMED,combined=False),
              branches=c.branches(path,b.SHA),names=names(path),town=town(path),palace=palace(path))
    check(c.branches(c.TIMED,c.SHA)==info['branches'],'Missing castle controls')
    check(c.c.verify_probes(c.TIMED,b.road.parent(),c.timed(),additional=c.scenes())==
          dict(slots=3072,bank53=3511,bank55=391,samples=229379),'Incomplete castle probes')
    check(p.verify_probes(path,b.road.parent(),image,additional=c.scenes()+[p.event(c.timed())])==
          info['palace']['routing']==info['town']['routing'],'Unexpected combined probes')
    info.update(sources=tracker(path),wallet=funds(path),exits=exits(path))
    info.update(campaign(path))
    info.update(old.spells(path,b.SHA))
    info['journal']=b.menu.verify(path/'journal',copies['no_menu'],image)
    info['battle']=b.actions.verify(path/'combat',copies['no_battle'],image,joint='english')
    info['formation']=sequoia_formations.verify(path/'formation',image,compact=True,basil=True)
    info['safety']=sycamore.safety(path/'safety',image,audience='basil')
    info['batteries']=saffron_imports.verify(path,b.SHA)
    return info
