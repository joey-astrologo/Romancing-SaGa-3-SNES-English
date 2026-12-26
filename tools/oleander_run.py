"""Controller-only observations on the Yarmouth square route."""
from . import narcissus as n, lobelia, kalmia_run as k, jasmine_run as j
from .remaster import check
r=n.r
ROOT=r.WORK/'oleander'
FIRST=50240


def parent():
    return n.apply(lobelia.read())


def capture(folder,cart,data,state,*,ram=()):
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as fp:
        fp.write(data)
    opts=dict(lo=int(state.stem[1:]),state=str(state.resolve()),shots=[len(data)],ram=ram,checkpoints=[],sha=r.sha(data))
    j.p.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),j.json.dumps(opts),module='tools.jasmine_run')


def schedule(case):
    if case=='rush':
        return k.tape(True)
    first,count={'souffle':(50406,1),'robin':(50472,4)}[case]
    moves=(10,0)+(5,10,0)*(count-1)
    return k.tape(True)[:first]+b''.join(bytes([button])*4+b'\xff'*56 for button in moves)+(b'\x08'*4+b'\xff'*30)*40


def record(root,base):
    from concurrent.futures import ThreadPoolExecutor
    from . import oleander_cancel as overlay
    trial=overlay.apply(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    data,shots=k.inputs('cold',True)
    def side(tag,img):
        where=root/tag
        k.c.capture(where/'cold',img,data,shots,ram=[*shots,50346,50398,50463,54126,54132,*range(54202,54218)],
                    checkpoints=[FIRST])
        state=where/'cold'/f's{FIRST}.bin'
        for case in ('rush','souffle','robin'):
            capture(where/case,img,schedule(case),state)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,img)for tag,img in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()
