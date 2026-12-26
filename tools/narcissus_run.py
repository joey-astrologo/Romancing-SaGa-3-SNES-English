"""Observed controller positions on both routes through B4A."""
from concurrent.futures import ThreadPoolExecutor
from . import jasmine_run as j, narcissus as n
from .remaster import check

CASES={
    'third':('katarina',22337,(2,3,4)),
    'second':('khalid',65522,(2,3,4,5)),
    'short':('khalid',65682,(10,11,12)),
    'before':('khalid',67062,(6,8)),
    'after':('khalid',68022,(6,7,9)),
}
ROOT=n.ROOT/"final"


def tape(case,tail=0):
    actor,press,rows=CASES[case]
    if actor=='khalid':
        f=j.f
        prefix=bytes([255])*f.a.FIRST+bytes(255 if v is None else v for v in f.actions()[0][:press-f.a.FIRST])
    else:
        prefix=j.before(actor)
    if case in ("before","after"):
        prefix=prefix[:-60]+bytes([255])*60
    buttons=(10,0)+(5,10,0)*(len(rows)-1)
    return prefix+b''.join(bytes([b])*4+b'\xff'*56 for b in buttons)+(bytes([8])*5+b'\xff'*35)*tail


def capture(folder,image,case,tail=0):
    data=tape(case,tail)
    state=j.STATE/('route/s21790.bin'if CASES[case][0]=='katarina'else 'khalid/cpu65344.bin')
    pos=j.START[CASES[case][0]]
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as fp:
        fp.write(data)
    opts=dict(lo=pos,state=str(state),shots=[len(data)],ram=[],checkpoints=[],sha=j.r.sha(data))
    j.p.t.walk.road.g.h._capture(folder,image,j.r.sha(image),str(path.resolve()),j.json.dumps(opts),module='tools.jasmine_run')


def replay(root,base,trial,tail=0):
    check(n.apply(base)==trial,'Unrelated changes')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/key/tag,image,key,tail)for key in CASES
              for tag,image in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


def originals(root,trial):
    from . import dahlia_check as d
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(d.m.q.q.f.capture,root/'khalid',trial),
              pool.submit(d.run.victory,root,trial)]
        jobs.extend(pool.submit(j.capture,root/'jasmine'/hero,trial,hero,'restore')for hero in j.START)
        for job in jobs:
            job.result()


def record(root=ROOT,base=None):
    from . import narcissus_draw
    parent=n.parent()if base is None else base
    img=n.apply(parent)
    replay(root,parent,img,tail=45)
    originals(root,img)
    narcissus_draw.replay(root/'draw',parent,img)
