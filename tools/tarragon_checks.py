"""Paired Myules visits and the entire Thomas route on Tarragon."""
from . import tarragon as t, rosemary_checks as prior, parsley_pub_check as counter
from . import marjoram_checks as base, story_map,sycamore
from .remaster import check

root,r,p=t.FINAL,t.r,t.parent


def tracker():
    return story_map.write(root,root/'extra',t.SHA,'Tarragon',throne=True,audience='tarragon',palace=root/'palace')


def files(d):
    return {v.relative_to(d)for v in d.rglob('*')if v.suffix in ('.tsv','.png','.json','.bin','.z')or v.name=='sha256.txt'}


def unchanged(label,*,build=t):
    a,b=p.FINAL/label,build.FINAL/label
    paths=files(a)
    check(paths and paths==files(b),'Different evidence '+label)
    for path in paths:
        left,right=[(d/path).read_bytes()for d in (a,b)]
        if path.name=='sha256.txt' and left.strip()==p.SHA.encode():
            check(right.strip()==build.SHA.encode(),'Wrong image '+str(b/path))
        else:
            check(left==right,'Different sample '+str(b/path))


def town(*,build=t):
    from . import dill_checks as totals
    root=build.FINAL
    data={}
    for label,expected in totals.TOTALS.items():
        a,b=p.FINAL/label,root/label
        paths=files(a)
        check(paths==files(b),'Changed city evidence '+label)
        runs=frames=0
        for path in paths:
            left,right=[(d/path).read_bytes() for d in (a,b)]
            if path.name=='sha256.txt':
                check((left.strip(),right.strip())==(p.SHA.encode(),build.SHA.encode()),'Different town image')
                continue
            if path.name=='field.tsv':
                check(path.parent/'sha256.txt' in paths,'Missing city digest')
                runs+=1
                frames+=len(right.splitlines())
            if label=='palace' and str(path)in ('selector/lookups.tsv','markers53/routes.bin'):
                check(right==(root/path).read_bytes(),'Different palace table')
                if build is t:
                    check(right==(t.ROOT/'counter'/path).read_bytes(),'Different pub table')
            elif label=='town/pub' and path.parent.name in ('cold','cancel','other'):
                for content,side in ((left,'control'),(right,'trial')):
                    check(content==(t.ROOT/'counter'/side/path).read_bytes(),'Different pub replay '+str(path))
            else:
                check(left==right,'Unexpected city change '+str(b/path))
        pictures=sum(path.suffix=='.png'for path in paths)
        check((runs,pictures,frames)==expected,'Incomplete town '+label)
        data[label]=dict(runs=runs,pictures=pictures,frames=frames)
    return data


def pub(gallery=False):
    folder=t.ROOT/'counter'
    control,trial=t.read('silent'),t.read()
    for key in ('selector/lookups.tsv','markers53/routes.bin'):
        check((t.ROOT/'silent'/key).read_bytes()==(p.FINAL/key).read_bytes(),'Different pub control routing')
    result=counter.verify(folder,control,trial,reference=t.ROOT/'silent')
    result['edges']=counter.verify_edges(folder,control,trial)
    if gallery:
        counter.gallery(folder)
    return result


def routes(*,build=t):
    from . import magnolia
    root=build.FINAL
    proof=prior.routes()['routes']
    for name in ('control','trial','slow','reunion','ellen','julian','monika','sarah','thomas'):
        unchanged('routes/'+name,build=build)
    check((root/'routes/test.sfc').read_bytes()==build.read(),'Wrong campaign image')
    return dict(routes=proof,items=magnolia.battle_items(root,build.read(),candidate=build.SHA))


def bedroom(*,build=t):
    unchanged('bedroom',build=build)
    return dict(prior.bedroom(),sha256=build.SHA)


def journey(*,build=t,battle=t.battle):
    folder=build.FINAL/'route'
    base.prior.old.prev.prev.route.recording(folder,build.SHA,base.f.t.SHOTS)
    check(build.TRACE==battle.TRACE==r.sha((folder/'field.tsv').read_bytes()),'Wrong Thomas trace')
    battle.route(build.ROOT/'battle',folder,build.SHA)
    for item in (p.FINAL/'route').iterdir():
        if item.suffix in ('.png','.bin','.json'):
            check((folder/item.name).read_bytes()==item.read_bytes(),'Different Thomas sample '+item.name)
    return dict(base.journey(build=p),sha256=build.SHA)


def verify(*,gallery=False):
    check(all(t.read(k)==v for k,v in t.images().items()),'Incorrect Tarragon composition')
    info=dict(sha256=t.SHA,pub=pub(gallery),squall=prior.squall(build=t),
              battle=t.battle.verify(t.ROOT/'battle',t.read('story'),t.read(),write=gallery),
              town=town(),journey=journey(),bedroom=bedroom(),sources=tracker(),routing=base.probes(build=t),
              safety=sycamore.safety(root/'safety',t.read(),audience='tarragon'),
              exits=base.prior.prev.exits_on(root,t.SHA,'tarragon'),
              sarah=base.prior.old.previous.sarah(root/'keyboard/camp',t.SHA))
    from . import sequoia_formations
    info['formation']=sequoia_formations.verify(root/'formation',t.read(),compact=True,thyme=True,
        repeat_n3=t.ROOT/'repeat/n3',repeat_n6=t.ROOT/'repeat/n6')
    for name in ('guest','wallet','menus','batteries','names'):
        info['keyboard' if name=='names' else name]=getattr(base,name)(build=t)
    info.update(base.spells(build=t,gallery=gallery,title='Tarragon'),**routes())
    return info
