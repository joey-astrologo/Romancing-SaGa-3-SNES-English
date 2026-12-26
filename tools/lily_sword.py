"""Katarina B4A. Inspect every changed RAM sample, then continue the fight."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import lily as u,narcissus_run as n
from .remaster import check
r=u.r
ROOT=u.FINAL/'katarina'
START=n.j.START['katarina']
STOP=24617
RAM=list(range(24484,STOP+1))


def record(root=ROOT):
    def one(side,image):
        folder=root/side
        path=folder.with_suffix('.keys')
        data=n.tape('third',120)
        check(data[:STOP]==n.tape('third',45),'Different Katarina inputs')
        with path.open('xb')as out:
            out.write(data)
        opts=dict(lo=START,state=str((n.j.STATE/'route/s21790.bin').resolve()),shots=[STOP,len(data)],
                  ram=RAM,checkpoints=[],sha=r.sha(data))
        n.j.p.t.walk.road.g.h._capture(folder,image,r.sha(image),str(path.resolve()),json.dumps(opts),
                                        module='tools.jasmine_run')
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(one,s,c)for s,c in [('base',u.parent.read()),('trial',u.read())]]
        for job in jobs:
            job.result()
