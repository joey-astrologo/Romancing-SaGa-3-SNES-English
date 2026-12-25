"""Sage. Rebuild from aligned Thyme and capture independent controls."""
from . import sage_bedroom as bedroom, sage_actions as battle, sage_menu as menu
from .remaster import check

r,t=bedroom.r,bedroom.t
ROOT=r.WORK/'sage'
FIRST=ROOT/'combined'
FINAL=ROOT/'aligned'
SHA='ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1'
TIMED=ROOT/'timed'
PREVIOUS='b4da37d72c02ae6f1d7b7c0faa0833f6ad37a56e2db6e258e98da96ad900a111'
REJECTED='e79bd6196c0dfc528bce938cd8ef7ec9b73a71e8e3af40a7f5dbd82b2246c62c'
DIGESTS=dict(test=SHA,no_battle='16bf9e92f07a0bf6cb73972fafc0fac7ba27243e5185e59eecf727f4881bfec1',
             no_guest='9fb032d5b4c80a6658729bcca6267e8093345b51cfeada7eea6bcae8ec38e585',
             no_menu='d61969cf988e8876edff2b3622df9c1c33ddd8e7a592275ade2dede9e8d1b214')


def images():
    base=battle.parent()
    actions=battle.apply(base)
    story=bedroom.aligned(base)
    check(r.sha(story)=='374e849f1712166136662d1bceafd88ddf3b5b24e6a80c43ecb778b57588b59c' and
          r.sha(menu.apply(base))=='c813e6ee7fe71c25025647a823ce30da003391da447559f1ce2a89acdcd4a385',
          'Unexpected isolated Sage build')
    combined=bedroom.aligned(actions)
    copies=dict(test=menu.apply(combined),no_battle=menu.apply(story),no_menu=combined,no_guest=menu.apply(actions))
    check({k:r.sha(data)for k,data in copies.items()}==DIGESTS and bedroom.aligned(copies['no_guest'])==copies['test'],
          'Conflicting Sage patches')
    battle.pair_images(copies['no_battle'],copies['test'])
    return copies


def prepare():
    FINAL.mkdir(exist_ok=True,parents=True)
    for key,data in images().items():
        dest=FINAL/(key+'.sfc')
        if not dest.exists():
            with dest.open('xb') as out:
                out.write(data)
        check(dest.read_bytes()==data,'Existing Sage file differs')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==DIGESTS[key],'Unexpected Sage image')
    return data


def scenes(base):
    info=t.scenes(base)
    more=bedroom.event(battle.parent())
    check(info['events'].keys().isdisjoint(more['events']) and set(info['bits']).isdisjoint(more['marks']),
          'Bedroom already installed')
    info['events'].update(more['events'])
    info['marks'].extend(more['marks'])
    info['bits']=sorted(info['bits']+more['marks'])
    check(len(info['events'])==65 and len(info['bits'])==4055,'Unexpected Sage event count')
    return info


def record(job):
    image=read()
    if job=='route':
        t.k.run(FINAL/'route',image,mode='start',points=t.SHOTS)
    else:
        t.record_on(job,FINAL,image,SHA,'sage-aligned')


if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor
    prepare()
    jobs=sys.argv[1:] or ('safety','campaign','spells','route','probes','exits','quest','town')
    with ProcessPoolExecutor(7)as pool:
        tasks={job:pool.submit(record,job)for job in jobs}
        for job,future in tasks.items():
            future.result()
            print(job,'ok',flush=True)
