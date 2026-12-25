"""Combine the four isolated Sorrel follow-ups with independent controls."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from . import sorrel as v, sorrel_targets as targets, chervil_julian as pub, chervil_julian_check as visit
from . import pidona_home as home,pidona_home_check as door,oregano_menu_awards as orders
from .remaster import check

r=v.r
ROOT=r.WORK/'cumin'
FINAL=ROOT/'paired'
SHA='6ae016fbb4c55810f57299e5c4d7037191eef042c1519052883eafb73602610e'
TRACE='716e828ff1bd0000fa46c5d859f549e9e6196da84ad1c96563f315a8afada665'
WALK='e99632d317cdd5d032bf9a7a0523daa1081f8f77e451c95d9563e00567cd8f70'
DOOR='0502f67f053feb988e106d5aae8653fd1fee19b5f8937be2c10830af487043e0'
HASHES=dict(test=SHA,no_army='07cd038589555398bbc21b8a61f7bfd348033da52cd47810b7c040e99f87cb87',
            no_home='b3cccc23b4f85f3b91a345a09f86b57fef94534988bfffd651902bbed9b6781e',
            no_target='9243b3ab241b621bb596d37eb00b38b67675a3f530aeb20f51dbe1f44eda4e00',
            no_julian='6141c1bef7886668b8eb0e4aa390058716b0c1d0ec0a74fa980e4e00776fa1c2')


def army(base):
    original=orders.p.build()
    edits=orders.edits(original)
    join=v.scene.yew.join
    check(join(original,original,edits)==orders.apply(original)and
          base[orders.SLOTS:orders.END]==original[orders.SLOTS:orders.END] and
          orders.source(base)==orders.source(original),'Different award area or source')
    return join(base,original,edits)


def images():
    base=v.read()
    scene=pub.build(base)
    silent=targets.apply(home.build(scene))
    trial=army(silent)
    result=dict(test=trial,no_army=silent,no_home=army(targets.apply(scene)),
                no_target=army(home.build(scene)),no_julian=army(targets.apply(home.build(base))))
    check({k:r.sha(x)for k,x in result.items()}==HASHES and
          trial==home.build(result['no_home'])==pub.build(result['no_julian'])==targets.apply(result['no_target'])
          ==pub.build(home.build(targets.apply(army(base)))),'Different Cumin composition')
    return result


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,data in images().items():
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as stream:
                stream.write(data)
        check(read(key)==data,'Stale Cumin file')


def read(key='test'):
    image=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(image)==HASHES[key],'Changed Cumin image')
    return image


def record(job):
    cart=read()
    if job=='battle':
        targets.replay(ROOT/'targets',read('no_target'),cart,workers=2)
    elif job=='home':
        from . import pidona_home_cpu as cpu,parsley_dialogue_check as gate
        before=read('no_home')
        d=ROOT/'home'
        door.replay(d,before,cart)
        cpu.record(d/'cpu',before,cart)
        gate.probe(d/'command',cart,inn_limit=0xcc40,home=True)
        door.q.p.probes(ROOT/'native',before)
        v.panels.route(ROOT/'thomas-before',before)
    elif job=='pub':
        before=read('no_julian')
        ref=ROOT/'ellen'
        v.visit.f.capture(ref/'palace',before,candidate=r.sha(before))
        v.visit.pub.p.probes(ref,before)
        v.visit.capture(ref,'trial',before,'walk')
        visit.record(ROOT/'julian',before,cart,reference=ref)
    elif job=='army':
        for mode in ('matrix','default','luna'):
            for side,img in [('control',read('no_army')),('trial',cart)]:
                orders.record(ROOT/'army'/side/mode,img,mode)
    else:
        raise ValueError(job)


if __name__=='__main__':
    import sys
    prepare()
    with ProcessPoolExecutor(3)as pool:
        jobs={pool.submit(record,name):name for name in sys.argv[1:]or ('battle','pub','army','home')}
        for job in as_completed(jobs):
            print(jobs[job],job.exception()or 'ok',flush=True)
        for job in jobs:
            job.result()


EXTRA_BITMAPS=v.EXTRA_BITMAPS
LOW_MARKS=v.LOW_MARKS+50


def scenes(base):
    info=v.scenes(base)
    for event in (pub.event(read('no_julian')),home.event(read('no_home'))):
        # The doorman's 532 entry still starts at FB:68D1.
        overrides={key:span for key,span in event['events'].items() if key!=0x532}
        check(set(info['events']).isdisjoint(overrides)and set(info['bits']).isdisjoint(event['marks']),
              'Conflicting story updates')
        info['events'].update(overrides)
        for name in ('marks','bits'):
            info[name]=sorted(info[name]+event['marks'])
    check(len(info['bits'])==6064 and len(info['events'])==86,'Unexpected scene count')
    return info
