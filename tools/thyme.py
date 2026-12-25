"""Private Thyme ExHiROM build, including independent display controls."""
from unittest.mock import patch
from . import basil as b, thyme_kitchen as k, thyme_castle as castle, thyme_actions as battle, thyme_menu as menu
from .remaster import check

r=b.r
ROOT=r.WORK/'thyme'
FINAL=ROOT/'trial'
ALIGNED=ROOT/'aligned'
TUNED='e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610'
TUNED_TRACE='e33bbc0d9c31771fb44aeab6afd6a571d71564aa9e7e98658de97aa09b922560'
CLOSER=False
SHA='403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586'
TRACE='6e78fca4f6e5691005d0fa33fa167e22c3b84c4565391ecafaaa6f1c2d6bc16c'
SHOTS=tuple(sorted(set(b.SHOTS+k.SHOTS)))


def images(*,aligned=False):
    base=b.read()
    kitchen=k.build(base)
    check(r.sha(kitchen)=='d369c955c093de28c6b6bcb2a009e1e9f658ead7fde36ff46125a7b6520e80a8','Kitchen image')
    story=castle.build(kitchen)
    from . import thyme_aligned
    graphics=(thyme_aligned if aligned else battle).edits(base)
    def actions(x):
        return b.q.a.join(x,base,graphics)
    def signed(x):
        return menu.apply(x,closer=CLOSER)
    trial=signed(actions(story))
    check(trial==actions(signed(story))==castle.build(signed(actions(kitchen))),'Thyme edits overlap')
    return dict(test=trial,no_battle=signed(story),no_menu=actions(story),no_castle=signed(actions(kitchen)))


def prepare(root=FINAL):
    root.mkdir(parents=True,exist_ok=True)
    group=images(aligned=root==ALIGNED)
    check(r.sha(group['test'])==digest(root),'Wrong build')
    for key,data in group.items():
        dest=root/(key+'.sfc')
        if not dest.exists():
            with dest.open('xb') as out:
                out.write(data)
        check(dest.read_bytes()==data,'Existing image differs')
    return group['test']


def digest(root):
    return TUNED if root==ALIGNED else SHA


def read(root=FINAL):
    image=(root/'test.sfc').read_bytes()
    check(r.sha(image)==digest(root),'Incorrect Thyme image')
    return image


def scenes(base):
    town=b.scenes(base)
    parent=b.read()
    for group in (k.event(parent),castle.event(k.build(parent))):
        check(town['events'].keys().isdisjoint(group['events']) and set(town['bits']).isdisjoint(group['marks']),
              'Overlapping kitchen or guest data')
        town['events'].update(group['events'])
        town['marks'].extend(group['marks'])
        town['bits']=sorted(town['bits']+group['marks'])
    check(len(town['events'])==64 and len(town['bits'])==3955,'Thyme records')
    return town


def record_job(job,root=FINAL):
    profile="thyme-aligned" if root==ALIGNED else "thyme"
    record_on(job,root,read(root),digest(root),profile)


def record_on(job,root,image,candidate,profile):
    from . import anise_suite as prev
    check(r.sha(image)==candidate,'Incorrect recording cartridge')
    if job=='probes':
        prev.s.port.p.probes(root,image)
    elif job=='campaign':
        prev.s.record_previous_on(root,image,candidate)
        prev.s.dispatch_on(root,image,candidate)
    elif job=='safety':
        prev.prior.prev.sycamore.save_matrix(root,image)
        prev.s.redwood.record_batteries(root/'batteries',image)
    elif job=='spells':
        prev.prior.prev.spells.capture(root/'spells',image,candidate=candidate,workers=2)
    elif job=='town':
        prev.s.record_town(root,image,probes=False)
    elif job=='quest':
        prev.n.clue.pair(root/'clue/edit',image)
        for mode in prev.n.rooms.MODES:
            prev.n.rooms.capture(root/'rooms/edit',image,mode,'edit')
    elif job=='exits':
        from . import ash_roam as roam
        from concurrent.futures import ThreadPoolExecutor
        with patch.dict(roam.CARTS,{profile:(root,candidate)}),ThreadPoolExecutor(2)as pool:
            list(pool.map(lambda i:roam.capture(root/'exits',(profile,i),count=120,split=True),(0,5,6)))
    else:
        raise ValueError(job)
