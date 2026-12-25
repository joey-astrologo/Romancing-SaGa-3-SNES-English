"""Show of Wonders and the restored timing of all other item notices."""
from . import coriander as prev, coriander_battle_clock as clock, tarragon_show as show
from .remaster import check

r,scene,wide,pace=prev.r,prev.scene,prev.wide,prev.pace
ROOT=r.WORK/'chervil'
FINAL=ROOT/'cage'
SHA='bc550644c07ea8c2d238f7a6ce4f03cc85aa65d366baf1e1ede44e8388c9c30c'
TRACE=prev.TRACE
HASHES=dict(test=SHA,silent='6bdcc596fd3aec2a23b56f95097d0cba69ea2ffb584a9d49595bf215c6b12421',
            no_cage='26970de53842f392852499b0b0e5894d7e1ad0712216fca167467c28f2b853c6',
            story='38196f1b45ec9488ccd27ab8bb41a70bef41c37121203c87f64f78236ee5c828')
EXTRA_BITMAPS=prev.EXTRA_BITMAPS
LOW_MARKS=prev.LOW_MARKS
JOBS=('campaign','spells','route','battle','party','cage','town','saves','batteries','inn',
      'quest','bedroom','guest','formation','exits','probes','squall','movies','reference')


def battle(image):
    return clock.apply(prev.guard.apply(image))


def images():
    silent=show.build(clock.apply(prev.read('silent')))
    story=show.build(prev.read('story'))
    quiet=clock.apply(prev.read())
    trial=show.build(quiet)
    data=dict(test=trial,silent=silent,story=story,no_cage=quiet)
    check(trial==battle(story)==prev.layers(silent)[-1] and {k:r.sha(v)for k,v in data.items()}==HASHES,
          'Conflicting Chervil changes')
    return data


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,image in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(image)
        check(read(key)==image,'Different Chervil image')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==HASHES[key],'Wrong Chervil ROM')
    return data


def scenes(base):
    info=prev.scenes(base)
    extra=show.event(read('no_cage'))
    check(set(info['events']).isdisjoint(extra['events']) and set(info['bits']).isdisjoint(extra['marks']),
          'Cage event overlap')
    info['events'].update(extra['events'])
    for key in ('marks','bits'):
        info[key]=sorted(info[key]+extra['marks'])
    check(len(info['events'])==82 and len(info['bits'])==len(set(info['bits']))==5781,'Wrong cage coverage')
    return info


def record(job):
    image=read()
    if job=='cage':
        from . import tarragon_show_check
        tarragon_show_check.record(ROOT/'show',read('no_cage'),image)
    elif job=='reference':
        scene.inn.pub.p.probes(ROOT/'reference',read('no_cage'))
    elif job=='movies':
        for mode in pace.NAMES:
            scene.members.c.pub.h._capture(ROOT/'movies'/mode,image,SHA,mode,
                  str((scene.ROOT/'members/trial/natural/entry.bin').resolve()),module='tools.rosemary_pub_pace')
    else:
        prev.record_on(job,ROOT,FINAL,read,SHA,'chervil')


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
