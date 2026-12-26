"""Recreate and validate the Sundew release and each comparison control."""
import argparse
import json
from . import sundew as m,verbena_stage as prior
from . import verbena_speed_check as title_check,marigold_council as council
from .remaster import check

v,r,root,folder,patch=m.v,m.r,m.ROOT,m.FINAL,prior.patch
LAYERS=dict(story=m.m.sr.SHA,dream=m.DREAM,title=m.m.speed.SHA)


def entries():
    return [dict(records=list(m.m.story.SOURCES),events=sorted(e for group in m.m.story.GROUPS.values() for e in group)),
            dict(records=list(m.dream.SOURCES),events=sorted(e for group in m.dream.GROUPS.values() for e in group))]


def old_menus(cart):
    recent=json.loads((v.ROOT/'verified.json').read_text())
    old=prior.prior.menu.verify(folder,cart,m.SHA)
    policy=prior.prior.council.joined(folder/'policy',cart,m.SHA)
    army=prior.prior.army.joined(folder/'military',cart,m.SHA)
    dev=v.dev.joined(folder/'development',cart,m.SHA)
    for name,data,key in [('menu',old,'sha256'),('policy',policy,'sha256'),
                          ('military',army,'trial'),('development',dev,'trial')]:
        check(json.loads(json.dumps(data))==dict(recent[name],**{key:m.SHA}),'Changed '+name)
    return dict(menu=old,policy=policy,military=army,development=dev)


def title(control,cart):
    data=title_check.verify(folder/'speed',control,cart)
    check(data['cold']['frames']==54350 and sum(data['changed'].values())==68,
          'Changed Yarmouth pictures')
    return data


def focused():
    from . import sundew_story as story
    images=m.build()
    check(tuple(map(r.sha,images))==(m.WITHOUT,m.CONTROL,m.TEXT,m.SHA),'Changed controls')
    for key,image in zip(('without','control','text','test'),images):
        check((folder/(key+'.sfc')).read_bytes()==image,'Wrong capture image '+key)
    cart=images[-1]
    data=m.fields()
    marks=v.prev.verify_markers(cart,data)
    check(len(marks)==3676 and [sorted(d['events']) for d in data[-2:]]==[row['events'] for row in entries()],
          'Unexpected mark count or script list')
    repair=v.repair.verify(folder/'repair',cart,m.SHA,marks)
    check(repair==dict(json.loads((v.repair.ROOT/'results.json').read_text()),sha256=m.SHA),'Changed Thomas route')
    outpost=council.verify(folder/'outpost',cart)
    speed=title(*images[2:])
    routes=v.prev.prev.routes.verify(folder/'routes',cart)
    check(routes==dict(palace_pairs=10,workshop=12,panels=97),'Changed earlier route')
    menus=old_menus(cart)
    scenes=story.verify()
    check(scenes==json.loads((folder/'scenes.json').read_text()),'Different Pidona totals')
    return dict(scenes=scenes,outpost=outpost,controls=routes,repair=repair,speed=speed,**menus)


def verify():
    source=r.rom_bytes()
    image=m.read()
    encoded=patch.encode(source,image,m.SHA)
    check(r.sha(encoded)==m.IPS and patch.apply(source,encoded)==image,'Wrong Sundew IPS')
    checks=focused()
    return dict(source=r.sha(source),parent=v.SHA,sha256=m.SHA,patch=m.IPS,layers=LAYERS,
                fields=entries(),safety=m.safety(),**checks)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=verify()
    (root/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),m.read(),m.SHA,'Sundew'),sep='\n')
    print(report['safety']['saves'])
