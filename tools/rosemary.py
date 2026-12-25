"""Rosemary · Gate speakers, two of Monika's battle titles and army menus."""
from . import parsley as parent, parsley_dialogue as gate, parsley_battle as battle, rosemary_orders as orders
from .remaster import check

r=parent.r
ROOT=r.WORK/'rosemary'
FINAL=ROOT/'campaign'
SHA='49e1a595ab7c83012e7c5f80b26a546bbc149e0a49e70f588594f481fd276643'
HASHES=dict(test=SHA,silent='c3736683a057e2c4768cb2ca2d194575fe78eebe6667ecf22a93f3c6a1a97458',
            combat='93b8a639c44ac3d5e4b73b84a05a7cddf21ea5cd362fe720872cb8310f19fa03',
            army='56639cc58a13182e4da7f25ea8ff1d7d938425c9af6d7fa545705e9426530c88')
EXTRA_BITMAPS=parent.EXTRA_BITMAPS
LOW_MARKS=3300
JOBS=('campaign','town','saves','batteries','battle','gates','quest','bedroom','spells','exits','route','guest','formation','probes')


def menu(base):
    f=orders.f
    return orders.apply(f.guard(f.apply(orders.m.apply(base))))


def images():
    base=parent.read()
    commands=menu(base)
    silent=battle.apply(commands)
    combat=gate.build(commands)
    army=battle.apply(gate.build(base))
    trial=gate.build(silent)
    result=dict(test=trial,silent=silent,combat=combat,army=army)
    check(trial==battle.apply(combat)==menu(army) and {k:r.sha(v)for k,v in result.items()}==HASHES,
          'Rosemary layers disagree')
    return result


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,image in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(image)
        check(read(key)==image,'Different Rosemary image')


def read(key='test'):
    data=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(data)==HASHES[key],'Wrong Rosemary ROM')
    return data


def scenes(base):
    info=parent.scenes(base)
    marks=gate.speakers(parent.read())['marks']
    info['marks']=sorted(info['marks']+marks)
    info['bits']=sorted(info['bits']+marks)
    check(len(info['events'])==73 and len(info['bits'])==len(set(info['bits']))==5485,'Unexpected gate coverage')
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
        battle.replay(ROOT/'battle',read('combat'),image)
    elif job=='gates':
        from . import parsley_dialogue_check
        parsley_dialogue_check.record(ROOT/'gates',read('silent'),image,routes=False)
    else:
        parent.parent.record_on(job,FINAL,image,SHA,'rosemary')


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
