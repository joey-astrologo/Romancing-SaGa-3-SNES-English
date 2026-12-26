"""Resume the unedited walk into Muse's house."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import foxglove_follow_run as prev, firefly as e

START=prev.START
r=e.r


from .remaster import check

EXTRA=(140290,141170,142270,144470)
NAMES=('Luna','stock','WWWWWWWW','I')
ROOT=e.ROOT/'timed'


def inputs(english):
    _,data,_=prev.first.inputs('walk')
    tape=bytearray(data)
    presses=list(range(139960,146121,220))
    if english:
        for tick in EXTRA:
            check(tape[tick:tick+3]==bytes([255])*3,'Occupied input')
            tape[tick:tick+3]=b'\x08'*3
        presses+=EXTRA
    offset=0 if english else -4
    return bytes(tape),[tick-12 for tick in sorted(presses)]+[146320+offset,147420+offset,149840]


def record(root,cart,en,name):
    folder=root/name/('trial'if en else 'base')
    state=prev.EVIDENCE/f's{START}.bin'
    data,shots=inputs(en)
    if name=='Luna':
        return prev.c.capture(folder,cart,data,shots,state=state,ram=shots+[prev.SWITCH,150060])
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(data)
    opts=dict(lo=START,state=str(state.resolve()),shots=shots+[len(data)],checkpoints=[],
              ram=[prev.SWITCH,*shots,150060],sha=r.sha(data),name=name)
    prev.c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.firefly_run')


def paired(root,base,trial):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(record,root,cart,en,name) for name in NAMES for en,cart in ((False,base),(True,trial))]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==prev.SWITCH:
            encode=prev.staff.c.b.prior.assist.encoded
            old,new=(encode(3,v)for v in ('Luna',opts['name']))
            check(ctypes.string_at(ptr+0xf300,len(old))==old and len(old)==len(new),'Wrong name data')
            ctypes.memmove(ptr+0xf300,new,len(new))
    prev.c.worker(*sys.argv[1:],before_sample=before)
