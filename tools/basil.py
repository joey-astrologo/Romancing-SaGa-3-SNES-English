"""Private combined Basil trial from the checked Saffron A image."""
import sys
from unittest.mock import patch
from . import basil_castle as castle, basil_sinon as sinon, basil_actions as actions, basil_menu as menu
from .remaster import check

q,r,s=castle.q,castle.r,castle.s
road=castle.road
ROOT=r.WORK/'basil'
SHA='7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890'
FINAL=ROOT/'synced'
SHOTS=tuple(sorted(set(s.SHOTS+s.castle.VISIT_PAGES+s.PIDONA+sinon.EN+(114405,123088,131820))))


def images(*,both=False):
    base=castle.parent()
    cave=castle.timed()
    check(r.sha(cave)=='3d9fac768aad9f6b70e94c80b983d000e110a1df20bb7d6d4738202182f412fc','Changed castle build')
    story=sinon.joined(cave)
    battle=actions.edits(base,both=both)
    no_menu=q.a.join(story,base,battle)
    no_battle=menu.apply(story)
    trial=menu.apply(no_menu)
    check(q.a.join(no_battle,base,battle)==trial,'Basil display changes collide')
    return dict(test=trial,no_menu=no_menu,no_battle=no_battle,story=story)


def prepare(path=FINAL):
    group=images()
    check(r.sha(group['test'])==SHA,'Unknown Basil build')
    path.mkdir(parents=True,exist_ok=True)
    for name,image in group.items():
        target=path/(name+'.sfc')
        if not target.exists():
            with target.open('xb') as file:
                file.write(image)
        check(target.read_bytes()==image,'Different existing trial')
    return group['test']


def read(path=FINAL):
    data=(path/'test.sfc').read_bytes()
    check(r.sha(data)==SHA,'Incorrect Basil image')
    return data


def record(folder,image,mode='english'):
    road.g.h._capture(folder,image,r.sha(image),mode,module='tools.basil')


def worker(digest,mode):
    check(mode in ('joint','english'),'Unknown Basil tape')
    tape=sinon.tape(mode)
    windows={'travel':(109130,117435),'dock':(119350,123450),'handoff':(112300,114405)}
    with patch.object(road,'SHOTS',SHOTS),patch.dict(road.WINDOWS,windows),patch.object(road,'readable',return_value=tape):
        road.worker(digest,'read-base','')


if __name__=='__main__':
    worker(*sys.argv[1:])


def record_job(job,root=FINAL):
    from . import anise_suite as prev
    image=read(root)
    if job=='campaign':
        prev.s.record_previous_on(root,image,SHA)
        prev.s.dispatch_on(root,image,SHA)
    elif job=='safety':
        prev.prior.prev.sycamore.save_matrix(root,image)
        prev.s.redwood.record_batteries(root/'batteries',image)
    elif job=='spells':
        prev.prior.prev.spells.capture(root/'spells',image,candidate=SHA,workers=2)
    elif job=='town':
        prev.s.record_town(root,image,probes=False)
    elif job=='quest':
        prev.n.clue.pair(root/'clue/edit',image)
        for mode in prev.n.rooms.MODES:
            prev.n.rooms.capture(root/'rooms/edit',image,mode,'edit')
    elif job=='exits':
        from . import ash_roam as roam
        from concurrent.futures import ThreadPoolExecutor
        with patch.dict(roam.CARTS,{'basil':(root,SHA)}),ThreadPoolExecutor(2)as pool:
            list(pool.map(lambda i:roam.capture(root/'exits',('basil',i),count=120,split=True),(0,5,6)))
    else:
        raise ValueError(job)


def scenes(base):
    town=q.scenes(base,'A')
    prior=[s.events(road.parent())[0],s.victory.compile_event(q.a.read(),paired=True)]
    for record in prior:
        for key,span in record['events'].items():
            check(town['events'].pop(key)==span,'Wrong Saffron dialogue')
        for bit in record['marks']:
            town['marks'].remove(bit)
            town['bits'].remove(bit)
    lead,_,victory,_,bonus=castle.scenes()
    for record in [lead,victory,bonus,sinon.event(castle.timed())]:
        check(set(record['events']).isdisjoint(town['events']) and
              set(record['marks']).isdisjoint(town['bits']),'Basil script overlap')
        town['events'].update(record['events'])
        town['marks'].extend(record['marks'])
        town['bits']=sorted(town['bits']+record['marks'])
    check(len(town['events'])==61 and len(town['bits'])==3766,'Incomplete Basil text')
    return town
TRACE='d14ac7cbf60a24abac028cd43cb2cb813c699e0ccb547671158938c6f591fbd7'
