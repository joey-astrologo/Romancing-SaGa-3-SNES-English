"""Reproduce the Help menu and choices in Snes9x from the throne checkpoint."""
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
from . import hibiscus_help as h, gardenia_run as t
from .remaster import check


class Route(NamedTuple):
    row:int
    mode:str
    cursor:int
    caller:int


ROUTES={
    'main':Route(4,'none',0,0x910),
    'military':Route(0,'none',0,0x916),
    'domestic':Route(1,'none',2,0x937),
    'full1':Route(1,'full1',1,0x939),
    'full2':Route(1,'full2',1,0x93a),
    'money':Route(0,'money',4,0x916),
    'castle':Route(0,'castle',4,0x916),
}


def plan(route,key,trial):
    event=h.CALLS[route.caller]
    steps=[]
    if route.row!=4:
        steps.extend((136990+i*16,5)for i in range(route.cursor))
        steps.append((137080,8))
    if trial or event==0x952:
        steps.append((137340,key))
    steps.extend([(137620,key),(137980,0)])
    shots=[136836,137075,137270,137540,137900]
    return t.schedule(route.row,steps=steps,end=138280),shots


def record(root,base,test,matrix):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,route,key in matrix:
            for side,cart in (('control',base),('trial',test)):
                tape,shots=plan(route,key,side=='trial')
                jobs.append(pool.submit(t.capture,root/side/name,cart,tape,shots,route.mode,probes=(136565,136625)))
        for job in jobs:
            job.result()


def matrix():
    return [(name+'-'+key,route,btn)for name,route in ROUTES.items()for key,btn in [('a',8),('b',0)]]


def replay(root=h.ROOT):
    base=h.lobelia.read()
    test=h.build(base)
    check(h.r.sha(test)==h.SHA,'Wrong English trial')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(test)
    record(root,base,test,matrix())


JOINED=h.ROOT/'primrose'


def joined(root=JOINED):
    from . import primrose
    cart=primrose.read()
    check(cart==primrose.build(),'Different combined layer')
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,route,key in matrix():
            tape,shots=plan(route,key,True)
            jobs.append(pool.submit(t.capture,root/name,cart,tape,shots,route.mode,probes=(136565,136625)))
        for job in jobs:
            job.result()


def phases(root=h.ROOT):
    # Capture unmodified, adjacent frames around the two flickering lights.
    base=h.lobelia.read()
    for name in ('full1-a','full2-a'):
        route=ROUTES[name[:-2]]
        tape,shots=plan(route,8,False)
        t.capture(root/'phase'/name,base,tape,sorted(shots+[137899,137901]),route.mode)


def bypasses():
    for name,route in list(ROUTES.items())+[('both',Route(1,'both',0,0x938))]:
        steps=[]
        if route.row!=4:
            steps.extend((136990+i*16,5)for i in range(route.cursor))
            steps.extend([(137080,0),(137420,0)])
        tape=t.schedule(6 if route.row==4 else route.row,steps=steps,end=137680)
        yield 'escape-'+name,route,tape,[136836,137075,137290]


def bypass(root=h.ROOT):
    base=h.lobelia.read()
    test=h.build(base)
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,route,tape,shots in bypasses():
            for side,cart in (('control',base),('trial',test)):
                jobs.append(pool.submit(t.capture,root/side/name,cart,tape,shots,route.mode,probes=(136565,136625)))
        for job in jobs:
            job.result()


def joined_bypass(root=JOINED):
    from . import primrose
    cart=primrose.read()
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(t.capture,root/name,cart,tape,shots,route.mode,probes=(136565,136625))
              for name,route,tape,shots in bypasses()]
        for job in jobs:
            job.result()
