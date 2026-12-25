"""Two actual sister branches and additional assisted speaker comparisons."""
from concurrent.futures import ThreadPoolExecutor
from . import cumin_travel as t
from .remaster import check

w=t.previous.run
ROUTES={0x490:'tom',0x492:'khalid'}


def capture(folder,cart,hero,voice,key,gap,name):
    state=t.previous.ROOT/'trial/walk/turn.bin'
    # Both ROMs already have the English Sarah break.
    w.pub.h._capture(folder,cart,t.r.sha(cart),'trial',hero,name,str(gap),ROUTES[key],str(state.resolve()),
                     str(voice),module='tools.cumin_sisters_run')


def cases(full=False):
    for key in ROUTES:
        for voice in range(8):
            if voice not in t.LINES[key]and not full:
                continue
            hero='Ellen'if voice==5 else 'Sarah'
            for gap in (w.GAPS if full and voice in t.LINES[key]else (150,)):
                for name in (w.NAMES if full and voice in (4,5)else ('stock',)):
                    yield hero,voice,key,gap,name


def rel(hero,voice,key,gap,name):
    return f'{ROUTES[key]}/{t.show.NAMES[voice]}/{gap}/{name}'


def replay(root,full=False):
    base=t.parent()
    trial=t.build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(capture,root/side/rel(*case),cart,*case)
              for case in cases(full)for side,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


SHA='c1ceea15d8dbe9d0a8d039d727712bcdfe4ff15c96b063f41fb47a4678bf1864'
ROOT=t.ROOT/'final'


def older(root,base,trial):
    from . import cumin_travel_cpu as cpu
    v=t.previous.v
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(cpu.record,root/'cpu',base,trial),pool.submit(w.pub.p.probes,root,trial),
              pool.submit(v.e.f.capture,root/'palace',trial,candidate=SHA)]
        for job in jobs:
            job.result()
    v.capture(root,'trial',trial,'walk')
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(t.previous.previous.run.capture,root/'thomas'/str(g)/name,trial,name,g)
              for g in w.GAPS for name in t.previous.previous.run.NAMES]
        jobs.extend(pool.submit(w.capture,root/'ordinary'/hero/str(g)/name,trial,'trial',hero,name,g)
                    for g in w.GAPS for name in w.NAMES for hero in w.ACTORS)
        for job in jobs:
            job.result()


def record(root=ROOT):
    base=t.parent()
    trial=t.build(base)
    check(t.r.sha(trial)==SHA,'Changed trial')
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(older,root,base,trial),pool.submit(replay,root/'voices',True)]
        for job in jobs:
            job.result()
