"""Recheck combined Saffron recordings against prior independent game paths."""
from unittest.mock import patch
from . import saffron_trial as q, anise_suite as earlier, saffron_forest
from .remaster import check

a,r,castle=q.a,q.r,q.s.castle
seq=earlier.s


def high_reader():
    module=seq.port.p.x
    native=module.markers
    def markers(image):
        low=native(image)
        high=[castle.VISIT+8*i+j for i,byte in enumerate(image[castle.MASK:castle.MASK+384])
              for j in range(8) if byte&(1<<j)]
        check(len(low)==3163 and len(high)==312,'Unexpected split between event banks')
        return low+high
    return patch.object(module,'markers',markers)


def town(layout,root=q.TIMED):
    path=root/layout
    candidate=q.DIGESTS[layout]
    image=q.read(path,layout)
    info=q.scenes(seq.redwood.h.myules.first.SOURCE.read_bytes(),layout)
    with high_reader():
        result=seq.town_checks_on(path,image,candidate,info)
    for category,group in [('rooms',earlier.n.rooms.MODES),('clue',earlier.n.clue.MODES)]:
        values={}
        for name in group:
            ref,dest=[f/category/'edit'/name for f in (a.ROOT,path)]
            def files(folder):
                return {p.name for p in folder.iterdir() if p.suffix in ('.bin','.tsv','.png','.json')}
            checks=files(ref)
            if category=='clue':
                from . import saffron_jewel
                check(layout=='A','No jewel diagnostic for this layout')
                saffron_jewel.verify(path,name)
                # Every saved WRAM image and field row is checked above.
                checks={k for k in checks if k!='field.tsv' and not (k.startswith('w') and k.endswith('.bin'))}
            check((ref/'sha256.txt').read_text().strip()==a.SHA and
                  (dest/'sha256.txt').read_text().strip()==candidate and
                  'field.tsv' in files(ref) and files(ref)==files(dest) and
                  all((ref/n).read_bytes()==(dest/n).read_bytes() for n in checks),
                  'Quest change at '+category+'/'+name)
            values[name]=(earlier.n.rooms.movie(dest,candidate,name,True)[2] if category=='rooms' else
                          earlier.n.clue.read(dest,candidate,name,True)[0][-1][1])
        result[category]=values
    return result


def palace(layout,root=q.TIMED):
    path=root/layout
    digest=q.DIGESTS[layout]
    def combat(_,folder):
        for ref,sha in [(path/'combat/trial/khalid',digest),(a.ROOT/'palace/trial',a.SHA)]:
            check((ref/'sha256.txt').read_text().strip()==sha,'Wrong palace reference')
            for name in ('boss.z','boss.tsv'):
                check((folder/name).read_bytes()==(ref/name).read_bytes(),'Throne fight changed')
        check((folder/'field.tsv').read_bytes()==(path/'combat/trial/khalid/field.tsv').read_bytes(),
              'Khalid campaigns disagree')
    info=q.scenes(seq.redwood.h.myules.first.SOURCE.read_bytes(),layout)
    with high_reader():
        return seq.redwood.h.palace(path,candidate=digest,scenes=lambda base:info,compare_battle=combat)


def reunion(root,left,right):
    a.reunion(a.ROOT,left,a.ROOT/'routes/reunion/trial')
    candidate=(right/'sha256.txt').read_text().strip()
    check(candidate in q.DIGESTS.values(),'Wrong Saffron campaign')
    control=(root/'no_battle.sfc').read_bytes()
    check(a.join(control,q.s.clean(),q.battle.edits(q.s.clean()))==(root/'test.sfc').read_bytes(),
          'Unrelated battle overlay')
    for folder,key,sha in [(a.ROOT/'routes/reunion/trial','control',r.sha(control)),(right,'trial',candidate)]:
        full=root/'combat'/key/'khalid'
        check((full/'sha256.txt').read_text().strip()==sha and
              (full/'field.tsv').read_bytes().startswith((folder/'field.tsv').read_bytes()),
              'Different opening and battle traces')
    before,after=[(folder/'field.tsv').read_text().splitlines() for folder in (a.ROOT/'routes/reunion/trial',right)]
    diff=[]
    for x,y in zip(before,after):
        if x!=y:
            u,v=x.split(),y.split()
            check(len(u)==len(v)==14 and u[:12]+u[13:]==v[:12]+v[13:],'Changed palace gameplay')
            diff.append(int(u[0]))
    check(len(before)==len(after)==11734 and len(diff)==1012 and (diff[0],diff[-1])==(53371,57174),
          'Unexpected Spiderweb or Bite memory interval')


def tracker(layout,root=q.TIMED):
    from . import story_map
    path=root/layout
    return story_map.write(path,path/'extra',q.DIGESTS[layout],'Saffron-'+layout,
                           throne=True,audience='saffron',palace=path/'palace')


def campaign(root):
    path=root/'A'
    digest=q.DIGESTS['A']
    image=q.read(path,'A')
    game=earlier.game
    result=game.m.campaign_results(path,image,candidate=digest)
    result.update(menus=seq.panels(path,image,candidate=digest),
                  keyboard=game.b.camp(path/'keyboard',image,candidate=digest),
                  wallet=saffron_forest.wallet(path),pub=seq.redwood.pub(path,candidate=digest))
    return result


def spells(path,digest):
    from . import chestnut_spells,hemlock_preview
    trial=chestnut_spells.verify(path/'spells',candidate=digest)
    def lighting(folder):
        return {p.relative_to(folder):r.sha(p.read_bytes())for p in (folder/'spells').rglob('light.tsv')}
    expected=lighting(a.ROOT)
    check(len(expected)==80 and lighting(path)==expected,'Different spell lighting')
    return dict(spells=trial['summary'],margins=hemlock_preview.margins(trial))


def verify(root=q.TIMED):
    from . import saffron_imports, sequoia_formations, sycamore
    from concurrent.futures import ThreadPoolExecutor
    path=root/'A'
    image=q.read(path,'A')
    digest=q.DIGESTS['A']
    report=dict(sha256=digest,journey=q.verify('A',root),town=town('A',root),palace=palace('A',root))
    with ThreadPoolExecutor(2) as pool:
        save=pool.submit(sycamore.safety,path/'safety',image,audience='saffron')
        records=pool.submit(tracker,'A',root)
        report.update(spells(path,digest))
        report.update(campaign(root))
        report['equipment']=q.equipment.verify(path/'equipment',(path/'no_menu.sfc').read_bytes(),image)
        report['combat']=q.battle.verify(path/'combat',(path/'no_battle.sfc').read_bytes(),image)
        report['batteries']=saffron_imports.verify(path,digest)
        report['formation']=sequoia_formations.verify(path/'formation',image,compact=True)
        report['exits']=saffron_forest.exits(path)
        report['safety']=save.result()
        report['sources']=records.result()
    return report
