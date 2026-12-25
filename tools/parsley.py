"""Parsley. Pair the dungeon rescue with the Rapid Volley title and mastery."""
from . import oregano as parent,oregano_battle as volley,oregano_escape as rescue
from .remaster import check

r=parent.r
ROOT=r.WORK/'parsley'
FINAL=ROOT/'rescue'
STORY='22282c2508aab627b3519f1960995654eb1353d403852365aa9a394f78a5b64b'
COMBAT='bdf1e5f47f1e0a760944596ee7629d3e086e86dc6dd94201bc01b836bbc6a5a5'
SHA='01f462ea17fc84c39e3494b8e5686399b43e451b3b19bb8514ad42e02ae97d14'
JOBS=('rescue','battle','inn','saves','batteries',*(k for k in parent.JOBS if k!='safety'))
EXTRA_BITMAPS=parent.EXTRA_BITMAPS+((rescue.START,0x67a8e0,(rescue.END-rescue.START)//8),)


def images():
    base=parent.read()
    story,combat=rescue.apply(base),volley.apply(base)
    trial=volley.apply(story)
    check(trial==rescue.apply(combat) and (r.sha(story),r.sha(combat),r.sha(trial))==(STORY,COMBAT,SHA),
          'Different or overlapping rescue and battle edits')
    return dict(test=trial,story=story,combat=combat)


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,image in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(image)
        check(path.read_bytes()==image,'Different Parsley image')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==dict(story=STORY,combat=COMBAT,test=SHA)[key],'Wrong Parsley ROM')
    return data


def scenes(base):
    info=parent.scenes(base)
    extra=rescue.event(parent.read())
    check(set(info['events']).isdisjoint(extra['events']) and set(info['bits']).isdisjoint(extra['marks']),
          'Prison events overlap')
    info['events'].update(extra['events'])
    info['marks'].extend(extra['marks'])
    info['bits']=sorted(info['bits']+extra['marks'])
    check(len(info['events'])==73 and len(info['bits'])==len(set(info['bits']))==5437,'Wrong prison extent')
    return info


def record(job):
    image=read()
    if job=='inn':
        from . import oregano_escape_town
        oregano_escape_town.record(ROOT/'inn',parent.read(),image)
    elif job=='saves':
        from . import sycamore
        sycamore.save_matrix(FINAL,image)
    elif job=='batteries':
        from . import redwood
        redwood.record_batteries(FINAL/'batteries',image)
    elif job=='rescue':
        rescue.record(ROOT/'prison',read('combat'),image,workers=3)
    elif job=='battle':
        volley.replay(ROOT/'battle',read('story'),image)
    else:
        parent.record_on(job,FINAL,image,SHA,'parsley')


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
