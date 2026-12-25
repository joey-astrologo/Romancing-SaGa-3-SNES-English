"""Private Fennel cartridge and controls, starting from the verified Dill image."""
from . import dill as d, fennel_palace as palace, fennel_rows as rows, fennel_mastery as mastery
from .remaster import check

r,t=d.r,d.t
ROOT=r.WORK/'fennel'
FIRST=ROOT/'aligned'
FINAL=ROOT/'fixed'
SHA='e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317'
DIGESTS=dict(test=SHA,story='64f0fc9128c747e76793f0f14fd6be2a03dff44681bf38a8bba5c5d4c9106f2a',
             no_mastery='c6d7e876a9cbdbdc61856ac4e37f26fc5610f2ecc05903e1f975d12420f937d6')


def images():
    base=d.read()
    story=palace.apply(base)
    commands=rows.apply(story)
    image=mastery.apply(commands)
    copies=dict(test=image,story=story,no_mastery=commands)
    check({k:r.sha(v) for k,v in copies.items()}==DIGESTS,'Unexpected Fennel cartridge')
    check(rows.apply(mastery.apply(story))==image,'Overlapping battle edits')
    return copies


def prepare():
    FINAL.mkdir(exist_ok=True,parents=True)
    for key,data in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb') as out:
                out.write(data)
        check(path.read_bytes()==data,'Existing Fennel file differs')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==DIGESTS[key],'Wrong Fennel image')
    return data


def scenes(base):
    info=d.scenes(base)
    new=palace.event(d.read())
    check(set(info['events']).isdisjoint(new['events']) and set(info['bits']).isdisjoint(new['marks']),
          'Overlapping bedroom data')
    info['events'].update(new['events'])
    info['marks'].extend(new['marks'])
    info['bits']=sorted(info['bits']+new['marks'])
    check(len(info['events'])==69 and len(info['bits'])==4823,'Incomplete Fennel events')
    return info


def record(job):
    image=read()
    if job=='palette':
        from . import fennel_town
        fennel_town.record()
    elif job=='mastery':
        mastery.replay(FINAL/'mastery',read('no_mastery'),image)
    elif job=='rows':
        rows.replay(FINAL/'rows',read('story'),read('no_mastery'))
    elif job=='route':
        t.k.run(FINAL/'route',image,mode='start',points=t.SHOTS)
    elif job=='guest':
        from . import sage_guest
        sage_guest.record(FINAL/'guest',image)
    elif job=='formation':
        from . import sequoia_formations
        sequoia_formations.capture(FINAL/'formation',image)
    elif job=='bedroom':
        from . import fennel_route
        fennel_route.record_trial(FINAL/'bedroom',image)
    else:
        t.record_on(job,FINAL,image,SHA,'fennel')


if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor,as_completed
    prepare()
    jobs=sys.argv[1:] or ('safety','campaign','spells','route','probes','exits','quest','town','guest','formation','bedroom','palette','mastery','rows')
    with ProcessPoolExecutor(7)as pool:
        tasks={pool.submit(record,job):job for job in jobs}
        for result in as_completed(tasks):
            print(tasks[result],result.exception() or 'ok',flush=True)
        for result in tasks:
            result.result()
