"""Two throne routes using only the controller after the recorded start."""
import json
from unittest.mock import patch
from . import jasmine as j, peony_run as p, throne_farewell as f
from .remaster import check

r=j.r
STATE=j.pilot.ROOT/'battle'
START={'katarina':21790,'khalid':65344}
CHOOSE={'katarina':22337,'khalid':65522}


def before(actor):
    n=CHOOSE[actor]
    if actor=='katarina':
        data=p.t.victory()[0][:n]
    else:
        data=bytes([255])*f.a.FIRST+bytes(255 if v is None else v for v in f.actions()[0][:n-f.a.FIRST])
    return data


def capture(folder,cart,actor,case):
    data=script(actor,case)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as fp:
        fp.write(data)
    state=STATE/('route/s21790.bin'if actor=='katarina'else 'khalid/cpu65344.bin')
    opts=dict(lo=START[actor],state=str(state),shots=[len(data)],ram=[],checkpoints=[],sha=r.sha(data))
    p.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.jasmine_run')


def buttons(case):
    # L, B and Down let every highlighted row use the separate redraw.
    cycle=(7,7,5,5,5,7,7,7,7)
    undo=(7,7,10,0,5,10,0,5,10,0,5,10,0,7,7,7,10,0,7)
    if case=='cycle':
        keys=cycle
    elif case=='restore':
        keys=undo
    else:
        check(case in j.ROWS,'Unknown staff row')
        keys=(7,)*5 if case=='sun'else (7,7)+(5,)*list(j.ROWS).index(case)
    return b''.join(bytes([x])*4+bytes([255])*56 for x in keys)+(b'\x08'*5+b'\xff'*35)*48


def script(actor,case):
    return before(actor)+buttons(case)


def replay(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    from . import dahlia_run as d
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(d.victory,root,trial),pool.submit(d.m.q.q.f.capture,root/'khalid',trial)]
        for hero in START:
            for case in ('cycle','restore',*j.ROWS):
                for tag,cart in [('control',base),('trial',trial)]:
                    jobs.append(pool.submit(capture,root/'buttons'/hero/case/tag,cart,hero,case))
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    cfg=json.loads(sys.argv[3])
    with patch.object(p,'LO',cfg['lo']),patch.object(p,'END',90000):
        p.worker(*sys.argv[1:])


