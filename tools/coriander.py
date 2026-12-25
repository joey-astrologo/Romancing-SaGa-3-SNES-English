"""Joined Myules party list, timed refusals, inn branch and Cudgel guard."""
from . import tarragon as parent, tarragon_myules as scene, rosemary_pub_wide as wide
from . import rosemary_battle_guard as guard, rosemary_pub_pace as pace
from .remaster import check

r=parent.r
ROOT=r.WORK/'coriander'
FINAL=ROOT/'myules'
SHA='a9f00690cb16ec38dc2c4efb67664af8d8de4768903242d5d7d619c142f9fcff'
TRACE='3ab7e9f6fca967668198db60afea0e04237fc467b0678861ce2801384fef76df'
HASHES=dict(test=SHA,silent='e2e879ca8890adb9e78227db5dd4f030f2ec4605232e53b761c6b8e421b0bf11',
            unguarded='aa969a40a9b661993428b86848027d003308f4e7063b96a14ac6877bd7ffbd1b',
            story='1dd59cfc56d06660cc4aa9803743a3672690bce50e85c07b23e33f079625aced')
EXTRA_BITMAPS=parent.EXTRA_BITMAPS
LOW_MARKS=parent.LOW_MARKS+31
JOBS=('campaign','spells','route','battle','town','saves','batteries','quest','bedroom',
      'guest','formation','exits','probes','squall','party','inn')


def layers(base):
    party=scene.party.build(base,layout='center')
    center=scene.cry.build(party,True)
    return party,center,wide.matched(center)


def images():
    silent=guard.guarded(parent.read())
    story=layers(parent.read('story'))[-1]
    unguarded=wide.matched(scene.images()[2])
    trial=guard.guarded(unguarded)
    result=dict(test=trial,silent=silent,story=story,unguarded=unguarded)
    check(trial==layers(silent)[-1] and parent.battle.apply(story)==unguarded and
          {k:r.sha(v)for k,v in result.items()}==HASHES,'Conflicting Coriander layers')
    return result


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,image in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(image)
        check(read(key)==image,'Different Coriander image')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==HASHES[key],'Wrong Coriander ROM')
    return data


def scenes(base):
    info=parent.scenes(base)
    silent=read('silent')
    party,center,trial=layers(silent)
    check(trial==read(),'Different Coriander routing')
    for extra in (scene.party.event(silent),scene.cry.event(party,True),wide.event(center,timers=pace.TIMERS['B'])):
        events=extra.get('events',{})
        check(set(info['events']).isdisjoint(events) and set(info['bits']).isdisjoint(extra['marks']),
              'Myules event overlap')
        info['events'].update(events)
        for key in ('marks','bits'):
            info[key]=sorted(info[key]+extra['marks'])
    check(len(info['events'])==79 and len(info['bits'])==len(set(info['bits']))==5674,'Wrong Myules coverage')
    return info


def record(job):
    record_on(job,ROOT,FINAL,read,SHA,'coriander')


def record_on(job,ROOT,FINAL,read,SHA,profile):
    image=read()
    if job=='saves':
        from . import sycamore
        sycamore.save_matrix(FINAL,image)
    elif job=='batteries':
        from . import redwood
        redwood.record_batteries(FINAL/'batteries',image)
    elif job=='battle':
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(2)as pool:
            jobs=[pool.submit(parent.battle.frames.capture,ROOT/'battle'/k,read(cart))
                  for k,cart in [('control','story'),('trial','test')]]
            for future in jobs:
                future.result()
    elif job=='party':
        guest=scene.cry.build(read('silent'),True)
        center=scene.party.build(guest)
        scene.inn.pub.p.probes(ROOT/'guest',guest)
        scene.members.c.capture(ROOT/'guest/trial',guest,'two')
        scene.members.record(ROOT/'members',guest,center)
        pace.record_b(ROOT/'refusals',center,image)
    elif job=='inn':
        base=wide.matched(scene.party.build(read('silent')))
        check(scene.cry.build(base,True)==image,'Conflicting inn changes')
        scene.inn.pub.p.probes(ROOT/'pub',base)
        scene.inn.record(ROOT/'inn',base=base,versions=('wide',))
    elif job=='squall':
        from . import combat_art
        combat_art.capture(ROOT/'squall-replay',image)
    else:
        parent.parent.parent.parent.record_on(job,FINAL,image,SHA,profile)


if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor,as_completed
    prepare()
    with ProcessPoolExecutor(6)as pool:
        tasks={pool.submit(record,job):job for job in sys.argv[1:]or JOBS}
        for result in as_completed(tasks):
            print(tasks[result],result.exception()or 'ok',flush=True)
        for result in tasks:
            result.result()
