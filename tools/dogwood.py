"""Integrate Mikhail’s question with the guarded battle panels on Chestnut."""
from . import chestnut_preview as previous, battle_response as actions, throne_resolve as chapter
from .remaster import check

r=previous.r
ROOT=chapter.JOINED.parent
SHA=chapter.DOGWOOD
b=previous.b
m=b.c.m


def combine(source):
    check(r.sha(source)==previous.SHA,'Expected Chestnut')
    earlier,image=chapter.combined()
    check(actions.guarded(source)==earlier and
          actions.guarded(chapter.build(source))==image and
          b.c.add_scene(earlier,source,chapter)[0]==image and r.sha(image)==SHA,
          'Overlapping battle and field changes')
    return image


def build():
    return combine(previous.build())


def record(root,image):
    check(r.sha(image)==SHA,'Wrong Dogwood')
    rom=root/'test.sfc'
    if not rom.exists():
        rom.write_bytes(image)
    check(rom.read_bytes()==image,'Conflicting Dogwood image')


def story(root=ROOT):
    s=previous.story_map
    return s.write(root,root/'extra',SHA,'Dogwood',throne=True,audience='resolve',palace=root/'palace')


def wallet(root,image,*,candidate=SHA):
    from . import sycamore_digits as funds
    check(r.sha(image)==candidate,'Wrong Dogwood funds build')
    sample=funds._verify_mesen((funds.ROOT/'before',root/'after'),image,torch=True)
    funds._verify_saves(root,image)
    rows=[]
    for i in range(8):
        old,new=[folder/'forest'/str(i) for folder in (previous.ROOT,root)]
        left=funds.forest_outcome.record(old,previous.SHA,i)
        right=funds.forest_outcome.record(new,candidate,i)
        row=funds.forest_outcome.compare(left,right,i)
        check(left==right,'Forest difference for item '+str(i))
        for label in funds.item_forest.frames(i,True,None).values():
            funds._same((old,new),label+'.png')
        rows.append(row)
    return dict(sample,forest=rows)


def panels(root,*,candidate=SHA):
    match=dict(parent=BASELINE if candidate==GATE else chapter.SHA,candidate=candidate)
    data=actions.verify(root/'actions',**match,split=True)
    data['commands']=actions.shortcut_checks(root/'actions',**match)['total']
    return data


def spells(root):
    from . import chestnut_spells as sp
    data=sp.audit(root/'spells',candidate=SHA)
    before=sp.verify()
    check(dict(before,trial=SHA)==data,'Spell outcome or timing changed after palace edits')
    return data['summary']


def first_trial(root=ROOT):
    from . import dogwood_forest as forest
    image=build()
    check(image==(root/'test.sfc').read_bytes(),'Wrong Dogwood replays')
    v=dict(sha256=SHA,palace=chapter.verify_joined(root/'palace'),panels=panels(root),
           spells=spells(root),forest=[forest.diagnostic(i,root) for i in range(8)],
           menus=b.c.check_menus(root,image,candidate=SHA),
           keyboard=b.camp(root,image,candidate=SHA),safety=m.s.safety(root/'safety',image,audience='resolve'))
    v.update(m.campaign_results(root,image,candidate=SHA))
    v['sources']=story(root)
    return v


CARTS={'chestnut':(previous.ROOT,previous.SHA),'dogwood':(ROOT,SHA)}


def exits(folder,*,capture=False):
    from . import ash_roam as roam
    from unittest.mock import patch
    results={}
    with patch.object(roam,'CARTS',CARTS):
        for i in (0,6):
            if capture:
                def record_exit(side):
                    roam.capture(folder,(side,i),count=120,split=True)
                with m.ThreadPoolExecutor(2) as pool:
                    list(pool.map(record_exit,CARTS))
            samples=[roam.samples(folder,i,side,count=120,split=True)for side in CARTS]
            pairs=[roam.pair(a,z)for a,z in zip(*samples)]
            results[i]=dict(summary=roam.counts(pairs),pairs=pairs)
    return results


TIMED='71da7c3866f34a780a213aad2d7af9b98bf5a801260eb83147f97b2c1bfff428'
NEW=ROOT.parent/'timed'


def recheck_exits(*,capture=False):
    """Use the very same timings as the first study, including two B presses."""
    from . import ash_roam as roam
    from unittest.mock import patch
    folder=NEW/'exits'
    origin=ROOT/'exits'
    result={}
    with patch.object(roam,'CARTS',dict(CARTS,timed=(NEW,TIMED))):
        if capture:
            with m.ThreadPoolExecutor(2)as pool:
                jobs=[pool.submit(roam.capture,folder,('timed',i),count=120,split=True)for i in (0,6)]
                for job in jobs:
                    job.result()
        for i in (0,6):
            left=roam.samples(origin,i,'chestnut',count=120,split=True)
            right=roam.samples(folder,i,'timed',count=120,split=True)
            check(left==right,'Changed replay after forest battle '+str(i))
            pairs=[roam.pair(a,z)for a,z in zip(left,right)]
            result[i]=roam.counts(pairs)
    return result


def faerie(*,capture=False):
    """Vary both menu exits after using Faerie Stone on the timing revision."""
    from . import ash_roam as roam
    from unittest.mock import patch
    carts=dict(chestnut=CARTS['chestnut'],timed=(NEW,TIMED))
    folder=NEW/'exits'
    with patch.object(roam,'CARTS',carts):
        if capture:
            with m.ThreadPoolExecutor(2)as pool:
                jobs=[pool.submit(roam.capture,folder,(side,5),count=120,split=True)for side in carts]
                for job in jobs:
                    job.result()
        left,right=[roam.samples(folder,5,key,count=120,split=True)for key in carts]
        pairs=[roam.pair(a,z)for a,z in zip(left,right)]
        return dict(summary=roam.counts(pairs),pairs=pairs)


ACTOR='a3c5e3d9cc576b31c8566a8c5ffa6bdb221db7afdd333718345450d84cfd803a'
GATE='ab737b8036d33a8e206a87a1de3a90644c030bd69e06dfb83bc0f5e89afbb178'
BASELINE='a0839c6b91a9fb30e03ba0852c346b1c57d5bd50961609f386f2a754920b5a47'
FINAL=ROOT.parent/'gate'


def gate_images(actor):
    from . import loanne_gate as gate
    check(r.sha(actor)==ACTOR,'Unrecognized enemy slots')
    trial,_=b.c.add_scene(actor,gate.SOURCE.read_bytes(),gate)
    without=chapter.build(chapter.SOURCE.read_bytes())
    base,_=b.c.add_scene(without,gate.SOURCE.read_bytes(),gate)
    check((r.sha(base),r.sha(trial))==(BASELINE,GATE),'Changed gate overlay')
    return base,trial


def gate_exits(*,capture=False):
    from . import ash_roam as roam
    from unittest.mock import patch
    folder=FINAL/'exits'
    result={}
    with patch.object(roam,'CARTS',dict(CARTS,gate=(FINAL,GATE))):
        if capture:
            with m.ThreadPoolExecutor(2)as pool:
                jobs=[pool.submit(roam.capture,folder,('gate',i),count=120,split=True)for i in (5,0,6)]
                for job in jobs:
                    job.result()
        for i in (5,0,6):
            reference=NEW if i==5 else ROOT
            left=roam.samples(reference/'exits',i,'chestnut',count=120,split=True)
            right=roam.samples(folder,i,'gate',count=120,split=True)
            check(left==right,'Changed forest samples for item '+str(i))
            result[i]=roam.counts([roam.pair(a,z)for a,z in zip(left,right)])
    return result
