"""From Katarina's opening through the dungeon and the two party additions."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
from . import lotus as q, cumin_walk as walk, throne_promise
from .remaster import check

t,r=q.prior,q.r
ROOT=q.ROOT/'final'
SHA='6f10043af49c8ada8f3ceef2806ac9cea28a440da2f111d478a9d2d5373a499f'
LO=18620
STATE=t.ROOT/'meeting/trial/s18620.bin'
DEFAULT=q.h('8791a99650505050')
CUSTOM=('I','Luna','Katarina','WWWWWWWW')
CASES=('normal','fast','hold',*CUSTOM)


def schedule(case):
    check(case in CASES,'Unknown meeting case')
    step=75 if case=='fast'else 150
    taps=[18870+i*step for i in range(8)]
    if case=='hold':
        taps[-1]+=600
    tape=t.palace()
    for n in taps:
        tape+=bytes([255])*(n-len(tape))+bytes([8])*3
    tape+=t.moves('w147 u80 w140')
    shots=[18621,18730,*[v-10 for v in taps],taps[-1]+140]
    samples=[LO,18623,*shots,*[n+3 for n in taps]]
    return tape,shots,samples,taps


def worker(digest,path,settings,name):
    check(name in CUSTOM,'Unknown keyboard name')
    def rename(n,ptr):
        if n==LO:
            check(ctypes.string_at(ptr+0xf300,8)==DEFAULT,'Wrong starting name')
            ctypes.memmove(ptr+0xf300,q.name_entry.encode(name.ljust(8)),8)
    walk.worker(digest,path,settings,before_sample=rename)


def capture(folder,cart,case):
    tape,shots,ram,_=schedule(case)
    check(r.sha(STATE.read_bytes())=='18cafb6846635e988179f75f08842dac6cda5a2b1f821bceae134c3a1bca9af5','Wrong hallway')
    if case not in CUSTOM:
        cold=case=='normal'
        walk.capture(folder,cart,tape,shots,state=None if cold else STATE,ram=ram,
                     checkpoints=[LO,len(tape)-1]if cold else [])
        return
    button=folder.with_suffix('.keys')
    button.parent.mkdir(parents=True,exist_ok=True)
    with button.open('xb')as f:
        f.write(tape)
    opts=dict(lo=LO,state=str(STATE.resolve()),shots=shots+[len(tape)],ram=ram,checkpoints=[],sha=r.sha(tape))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(button.resolve()),json.dumps(opts),case,module='tools.lotus_run')


def battle():
    tape=schedule('normal')[0]+t.moves('u330 w140 '+'a3 w117 '*13+'w600')
    return tape,[20750,21230],[20880,22600],[22000,22420]


def record(root=ROOT):
    base=q.parent()
    image=q.build(base)
    check(r.sha(image)==SHA,'Wrong Lotus')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as f:
        f.write(image)
    with ThreadPoolExecutor(5)as pool:
        jobs=[]
        for tag,cart in [('control',base),('trial',image)]:
            jobs.append(pool.submit(throne_promise.probes,root/tag,cart))
            jobs.append(pool.submit(capture,root/tag/'normal',cart,'normal'))
        jobs.append(pool.submit(walk.capture,root/'town',image,t.adjusted(image),t.t.LONG_SHOTS,
                                checkpoints=[11824],ram=t.t.LONG_SAMPLES))
        for case in CASES[1:]:
            for tag,cart in [('control',base),('trial',image)]:
                jobs.append(pool.submit(capture,root/tag/case,cart,case))
        for job in jobs:
            job.result()
        tape,shots,samples,states=battle()
        for tag,cart in [('control',base),('trial',image)]:
            walk.capture(root/'battle'/tag,cart,tape,shots,state=root/tag/'normal/s20289.bin',
                         ram=samples,checkpoints=states)


def victory():
    # Katarina acts first on this branch. Select two techniques after her punch.
    start=21977
    tape=battle()[0][:21791]+bytes([255])*(start-21791)
    tape+=t.moves(' '.join('d5 w35'if i in (4,5,9,10)else 'a5 w35'for i in range(225)))
    return tape,[18860,19760,19910,20750,22216,22416,24000,25600,30770],[18620,19818,23000,24000,25600,30000,30240,30770],[21790,30290,30970]


def replay(root=ROOT):
    tape,shots,samples,states=victory()
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(walk.capture,root/'victory'/tag,cart,tape,shots,ram=samples,checkpoints=states)
              for tag,cart in [('control',q.parent()),('trial',(root/'test.sfc').read_bytes())]]
        for job in jobs:
            job.result()


def observe(digest,path,settings):
    """Replay the winning turns with an extra observer at video refresh."""
    from unittest.mock import patch
    lib=walk.road.a.library()
    from pathlib import Path
    samples=set(json.loads(settings).get('combat',[]))
    tick=0
    def sample(now,ptr):
        nonlocal tick
        tick=now
    class Tap:
        def __getattr__(self,name):
            return getattr(lib,name)
        def retro_set_video_refresh(self,callback):
            @type(callback)
            def collect(ptr,w,h,pitch):
                callback(ptr,w,h,pitch)
                if ptr and 21791<=tick<30240:
                    raw=ctypes.string_at(ptr,pitch*h)
                    pixels=b''.join(raw[y*pitch:y*pitch+2*w]for y in range(h))
                    ram=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                    if tick in samples:
                        Path(f'combat{tick}.bin').write_bytes(ram[0x2000:0xb000]+ram[0xf000:0xf500])
                    print(tick,w,h,r.sha(pixels),r.sha(ram[0x2000:0xb000]+ram[0xf000:0xf500]),
                          r.sha(ram[0x10000:]),file=log)
            self.keep=collect
            lib.retro_set_video_refresh(collect)
    tap=Tap()
    with open('boss.tsv','w')as log,patch.object(ctypes,'CDLL',return_value=tap):
        walk.worker(digest,path,settings,before_sample=sample)


def combat(root=ROOT,*,details=False):
    tape=victory()[0][:30241]
    folder='detail'if details else 'combat'
    diff=[]
    if details:
        a,b=[(root/'combat'/tag/'boss.tsv').read_text().splitlines()for tag in ('control','trial')]
        diff=[int(u.split()[0])for u,v in zip(a,b)if u!=v]
    def capture_turns(tag):
        cart=q.parent()if tag=='control'else(root/'test.sfc').read_bytes()
        source=root/'victory'/tag
        path=source.with_suffix('.keys')
        check(path.read_bytes()[:len(tape)]==tape,'Wrong combat input')
        path=root/folder/(tag+'.keys')
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb')as f:
            f.write(tape)
        opts=dict(combat=diff,lo=21790,state=str((source/'s21790.bin').resolve()),shots=[len(tape)],ram=[],checkpoints=[],sha=r.sha(tape))
        walk.road.g.h._capture(root/folder/tag,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.lotus_run')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture_turns,('control','trial')))


if __name__=='__main__':
    import sys
    (observe if len(sys.argv)==4 else worker)(*sys.argv[1:])
