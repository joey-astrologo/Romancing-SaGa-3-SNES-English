"""Oregano. Marjoram plus the confrontation, arrest and alternate preparation route."""
from . import oregano_palace as palace, marjoram as parent
from .remaster import check

SHA=palace.SHA
EXTRA_BITMAPS=((palace.scene.START,0x67a740,(palace.scene.END-palace.scene.START)//8),)
r=parent.r
ROOT=r.WORK/'oregano'
FINAL=ROOT/'arrest'
JOBS=('town','quest','safety','campaign','spells','route','exits','probes','formation','guest','bedroom')


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Unexpected Oregano cartridge')
    return image


def scenes(base):
    info=parent.scenes(base)
    scene=palace.scene.event(parent.read())
    check(set(info['events']).isdisjoint(scene['events']) and set(info['bits']).isdisjoint(scene['marks']),
          'Confrontation overlaps earlier scene')
    info['events'].update(scene['events'])
    info['marks'].extend(scene['marks'])
    info['bits']=sorted(info['bits']+scene['marks'])
    check(len(info['events'])==71 and len(info['bits'])==len(set(info['bits']))==5235,'Wrong confrontation extent')
    return info


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    image=palace.overlay()[1]
    path=FINAL/'test.sfc'
    if not path.exists():
        with path.open('xb')as out:
            out.write(image)
    check(read()==image,'Existing Oregano cartridge differs')


def record(job):
    record_on(job,FINAL,read(),SHA,'oregano')


def record_on(job,folder,image,digest,profile):
    check(r.sha(image)==digest,'Wrong recording cartridge')
    t=parent.f.t
    if job=='route':
        t.k.run(folder/'route',image,mode='start',points=t.SHOTS)
    elif job=='formation':
        from . import sequoia_formations
        sequoia_formations.capture(folder/'formation',image)
    elif job=='guest':
        from . import sage_guest
        sage_guest.record(folder/'guest',image)
    elif job=='bedroom':
        from . import fennel_route
        fennel_route.record_trial(folder/'bedroom',image)
    else:
        t.record_on(job,folder,image,digest,profile)


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor,as_completed
    import sys
    prepare()
    with ProcessPoolExecutor(6)as pool:
        tasks={pool.submit(record,job):job for job in sys.argv[1:]or JOBS}
        for result in as_completed(tasks):
            print(tasks[result],result.exception()or 'ok',flush=True)
        for result in tasks:
            result.result()
