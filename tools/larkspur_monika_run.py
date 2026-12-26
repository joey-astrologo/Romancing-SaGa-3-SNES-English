"""Retain the ordinary Julian visit and the separate 422 role setup from the forest study."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import larkspur_monika as s,larkspur_forest_run as u

r,q=s.r,u.q
SKIP=138314


def cases():
    for who in ('julian','monika'):
        for name in q.NAMES:
            yield who,name


def plan(lead,en):
    if lead=='julian':
        return u.plan()
    keys,shots=u.altplan()
    if en:
        s.check(keys[SKIP:SKIP+3]==q.u.move('a3'),'Wrong answer')
        keys=keys[:SKIP]+bytes([255])*3+keys[SKIP+3:]
    return keys,shots


def capture(folder,cart,lead,name,en):
    s.check(r.sha(u.BASE.read_bytes())==q.STATE_SHA,'Changed approach')
    if lead=='julian':
        return u.capture(folder,cart,lead,name)
    keys,shots=plan(lead,en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as handle:
        handle.write(keys)
    opts=dict(lo=q.START,state=str(u.BASE.resolve()),shots=[*shots,len(keys)],checkpoints=[],ram=[q.START,*shots],sha=r.sha(keys))
    q.u.c.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),name,
                                  module='tools.larkspur_forest_run')


def record(folder,cart,en=True,*,selected=None):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/lead/name,cart,lead,name,en)for lead,name in (selected or cases())]
        for job in jobs:
            job.result()


def paired(root,base,trial,*,selected=None):
    record(root/'control',base,False,selected=selected)
    record(root/'trial',trial,selected=selected)
