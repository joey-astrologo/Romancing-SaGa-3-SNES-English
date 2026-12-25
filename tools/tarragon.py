"""Shared pub responses and Thomas's formation, health and reward notices."""
from . import rosemary as parent, parsley_pub as pub, rosemary_battle as battle
from .remaster import check

r=parent.r
ROOT=r.WORK/'tarragon'
FINAL=ROOT/'notices'
SHA='e3fff252789b71a02d338c95879098737727e59e7e9399181e747c6a2dd6f0ce'
TRACE="f12a6aa0a7930131728e4eb8d36068d9cb7e83ce594b644079974811e312c4d4"
HASHES=dict(test=SHA,silent=battle.SHA,story='d621d2ee3397d213145a8dd2c942b6c1f6072f9e0ce4634057181b17ee3cccc0')
EXTRA_BITMAPS=parent.EXTRA_BITMAPS
LOW_MARKS=parent.LOW_MARKS+73
JOBS=('campaign','spells','route','battle','town','saves','batteries','quest','bedroom','counter',
      'guest','formation','exits','probes','squall')


def images():
    base=parent.read()
    story=pub.build(base)
    silent=battle.apply(base)
    trial=battle.apply(story)
    result=dict(test=trial,silent=silent,story=story)
    check(trial==pub.build(silent) and {k:r.sha(v)for k,v in result.items()}==HASHES,
          'Tarragon layers disagree')
    return result


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,image in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(image)
        check(read(key)==image,'Different Tarragon image')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==HASHES[key],'Wrong Tarragon ROM')
    return data


def scenes(base):
    info=parent.scenes(base)
    extra=pub.event(parent.read())
    check(set(info['events']).isdisjoint(extra['events']) and set(info['bits']).isdisjoint(extra['marks']),
          'Pub event overlap')
    info['events'].update(extra['events'])
    for field in ('marks','bits'):
        info[field]=sorted(info[field]+extra['marks'])
    check(len(info['events'])==76 and len(info['bits'])==len(set(info['bits']))==5558,'Wrong pub coverage')
    return info


def record(job):
    image=read()
    if job=='saves':
        from . import sycamore
        sycamore.save_matrix(FINAL,image)
    elif job=='batteries':
        from . import redwood
        redwood.record_batteries(FINAL/'batteries',image)
    elif job=='battle':
        battle.replay(ROOT/'battle',read('story'),image)
    elif job=='counter':
        from . import parsley_pub_check as counter
        control=read('silent')
        pub.pub.p.probes(ROOT/'silent',control)
        counter.record(ROOT/'counter',control,image)
        counter.record_edges(ROOT/'counter',control,image)
    elif job=='squall':
        from . import combat_art
        combat_art.capture(ROOT/'squall-replay',image)
    else:
        parent.parent.parent.record_on(job,FINAL,image,SHA,'tarragon')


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
