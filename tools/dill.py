"""Private Dill overlay for the storm, spell vendor and Loanne battle dialogue."""
from . import dill_layout as layout, dill_storm as storm, dill_mikhail as guard
from . import dill_menu as menu, dill_actions as battle
from .remaster import check

s,r=storm.s,storm.r
t=s.t
ROOT=r.WORK/'dill'
FIRST=ROOT/'wide'
FINAL=ROOT/'aligned'
REJECTED='5ea789a9e92376b79213853fe7f12565f26415be6812f9b29d508ef3dc729ab3'
SHA='b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743'
DIGESTS=dict(test=SHA,story='8d98338761a8552b0c1c23cf1c2a954884324d4d9e41ce1f8c5453a6cf95f971',
             no_battle='c79b78e3f68c392f09bab548baa09a3ce28e0ef90ef009a8ccf485e9bb726b66',
             no_menu='870fc5709f9c93e7e4d6376690118174638598e4b81296f3b01bf05466685492')


def event(base):
    first=storm.event(base,full=True,wide=True)
    other=guard.event(base,both=True)
    marks=first['marks']+other['marks']
    check(len(marks)==440,'Unexpected opening marker count')
    return dict(events={**first['events'],**other['events']},marks=marks,
                edits=first['edits']+other['edits']+layout.expand(base,marks,other['events'][0x845][1]))


def images():
    base=s.read()
    story=t.b.q.a.join(base,base,event(base)['edits'])
    a,b=menu.apply(story),battle.apply(story)
    copies=dict(test=menu.apply(b),no_battle=a,no_menu=b,story=story)
    check({k:r.sha(data)for k,data in copies.items()}==DIGESTS,'Unexpected Dill build')
    battle.pair_images(a,copies['test'])
    return copies


def prepare():
    FINAL.mkdir(exist_ok=True,parents=True)
    for key,data in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as writer:
                writer.write(data)
        check(path.read_bytes()==data,'Existing Dill file differs')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==DIGESTS[key],'Wrong Dill image')
    return data


def scenes(base):
    info=s.scenes(base)
    new=event(s.read())
    check(set(info['events']).isdisjoint(new['events']) and set(info['bits']).isdisjoint(new['marks']),
          'Opening overlap')
    info['events'].update(new['events'])
    info['marks'].extend(new['marks'])
    info['bits']=sorted(info['bits']+new['marks'])
    check(len(info['events'])==68 and len(info['bits'])==4495,'Incomplete Dill events')
    return info


def record(job):
    image=read()
    if job=='storm':
        from . import dill_weather
        dill_weather.record(FINAL/'storm')
    elif job=='route':
        t.k.run(FINAL/'route',image,mode='start',points=t.SHOTS)
    elif job=='guest':
        from . import sage_guest
        sage_guest.record(FINAL/'guest',image)
    elif job=='formation':
        from . import sequoia_formations
        sequoia_formations.capture(FINAL/'formation',image)
    else:
        t.record_on(job,FINAL,image,SHA,'dill')


if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor
    prepare()
    jobs=sys.argv[1:] or ('safety','campaign','spells','route','probes','exits','quest','town','guest','formation')
    with ProcessPoolExecutor(7)as pool:
        tasks={job:pool.submit(record,job) for job in jobs}
        for job,future in tasks.items():
            future.result()
            print(job,'ok',flush=True)
