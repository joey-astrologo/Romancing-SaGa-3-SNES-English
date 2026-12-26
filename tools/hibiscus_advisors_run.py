"""Assisted government invitations and answers from the Julian throne."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
from . import gardenia_run as t, primrose as p
from .remaster import check

ROOT=t.r.WORK/'hibiscus/advisors'
SEAT=t.SEAT
SETTINGS={'drills':{0xf4c3:0},'lure':{0xf4c3:2},'outpost':{0xf4c3:4},'leave':{0xf4e3:0x80}}
for key in ('drills','lure','outpost'):
    SETTINGS[key][0xf31c]=50000
    for funds in (9999,10000,10001):
        SETTINGS[key+str(funds)]={**SETTINGS[key],0xf31c:funds}


def worker(digest,path,settings,case):
    def prepare(tick,ptr):
        if tick==SEAT:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2) and ctypes.string_at(ptr+0xf000,1)==b'\x00','Wrong seat')
            ctypes.memmove(ptr+0xf484,b'\x0c\x00',2)
            for at,value in SETTINGS[case].items():
                size=4 if at==0xf31c else 1
                ctypes.memmove(ptr+at,value.to_bytes(size,'little'),size)
    t.t.t.t.walk.worker(digest,path,settings,before_sample=prepare)


def capture(folder,cart,case,tape,shots):
    check(t.r.sha(t.STATE.read_bytes())==t.t.m.prior.STATES['yes'],'Different throne checkpoint')
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as output:
        output.write(tape)
    opts=dict(lo=SEAT,state=str(t.STATE.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[SEAT,136325,136565,136625,*shots],sha=t.r.sha(tape))
    t.t.t.t.walk.road.g.h._capture(folder,cart,t.r.sha(cart),str(path.resolve()),json.dumps(opts),case,
                                module='tools.hibiscus_advisors_run')


def input_tape(end,steps):
    tape=bytearray(t.t.schedule('work')[0][:136371]+b'\xff'*(end-136371))
    for tick,key in steps:
        check(tick>=136371 and tick+3<end,'Input off tape')
        tape[tick:tick+3]=bytes([key])*3
    return bytes(tape)


def plan(case,key,english):
    if case=='full':
        return t.schedule(1,steps=[(137200,key),(137540,0)],end=137850),[136830,137065,137430]
    if case=='leave':
        return input_tape(137240,[(136730,key)]),[136550,136660,136950]
    steps=[]
    if case=='outpost' or (english and case=='drills'):
        steps.append((136730,8))
    steps.extend([(137040,8),(137350,8)])
    if key==5:
        steps.append((137700,5))
    steps.append((137810,0 if key==0 else 8))
    return input_tape(138480,steps),[136680,136980,137280,137620,137780,138180]


def record(root,cart,cases,english):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for case,key in cases:
            tape,shots=plan(case,key,english)
            folder=root/(case+'-'+str(key))
            if case=='full':
                jobs.append(pool.submit(t.capture,folder,cart,tape,shots,'both',probes=(136565,136625)))
            else:
                jobs.append(pool.submit(capture,folder,cart,case,tape,shots))
        for job in jobs:
            job.result()


CASES=[(case,key) for case in ('full','leave','drills','lure','outpost')for key in ([8,0]if case in ('full','leave')else [8,5,0])]


def replay(root=ROOT/'paired'):
    from . import hibiscus_advisors as h
    base=p.read()
    image=h.build(base)
    check(t.r.sha(image)==h.SHA,'Wrong advisor image')
    root.mkdir(parents=True,exist_ok=False)
    (root/'test.sfc').write_bytes(image)
    for side,cart in (('control',base),('trial',image)):
        record(root/side,cart,CASES,side=='trial')


def light_plan(key,delta):
    tape,shots=plan('drills',key,False)
    points=(137280,137620,*((138180,len(tape))if key==0 else (137780,)if key==5 else ()))
    return tape+b'\xff'*5,[j+delta for j in points]


def lights(root=ROOT/'paired'):
    for key in (8,5,0):
        capture(root/'phase'/f'{key}_-1',p.read(),'drills',*light_plan(key,-1))


def boundary():
    for case,first,last in (('drills',137368,137372),('lure',137368,137372),('outpost',137372,137375)):
        for when,length in ((first+2,1),(last+2,1),(first+2,10)):
            yield case,when,length


def probe_tape(case,tick,length,trial):
    orig,_=plan(case,0,trial)
    data=bytearray(orig[:137810]+b'\xff'*170)
    if length:
        data[tick:tick+length]=bytes(length)
    else:
        data[137350:137353]=b'\xff'*3
    return bytes(data),[136980,137280,137630]


def probes(root=ROOT/'paired'):
    for side,cart in (('control',p.read()),('trial',(root/'test.sfc').read_bytes())):
        with ThreadPoolExecutor(2)as pool:
            jobs=[]
            for case,tick,length in [*boundary(),('drills',0,0)]:
                args=probe_tape(case,tick,length,side=='trial')
                jobs.append(pool.submit(capture,root/side/f'{case}-{tick}-{length}',cart,case,*args))
            for job in jobs:
                job.result()


def matching(case,english):
    previous=137372 if case=='outpost'else 137368
    return previous+({'outpost':3}.get(case,4)if english else 0)


def ready(root=ROOT/'paired'):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for side,cart in (('control',p.read()),('trial',(root/'test.sfc').read_bytes())):
            for case in ('drills','lure','outpost'):
                english=side=='trial'
                tick=matching(case,english)+2
                for delta in (0,-1):
                    tape,_=probe_tape(case,tick+delta,1,english)
                    shots=[matching(case,False)+2,tick+6,137640]
                    jobs.append(pool.submit(capture,root/side/f'{case}_ready{delta}',cart,case,tape,shots))
        for job in jobs:
            job.result()


def minimums():
    return [case+str(funds)for case in ('drills','lure','outpost')for funds in (9999,10000,10001)]


def amounts(root=ROOT/'paired'):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for side,cart in (('control',p.read()),('trial',(root/'test.sfc').read_bytes())):
            for case in minimums():
                jobs.append(pool.submit(capture,root/side/case,cart,case,input_tape(136815,[]),[136715]))
        for job in jobs:
            job.result()


def repeat_help(root=ROOT/'paired'):
    from . import hibiscus_help_run as help_run
    test=(root/'test.sfc').read_bytes()
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,route,key in help_run.matrix():
            tape,shots=help_run.plan(route,key,True)
            jobs.append(pool.submit(t.capture,root/'help'/name,test,tape,shots,route.mode,probes=(136565,136625)))
        for name,route,tape,shots in help_run.bypasses():
            jobs.append(pool.submit(t.capture,root/'help'/name,test,tape,shots,route.mode,probes=(136565,136625)))
        for job in jobs:
            job.result()



def all_checks(root=ROOT/'paired'):
    from . import kalmia_probes
    replay(root)
    lights(root)
    probes(root)
    ready(root)
    amounts(root)
    repeat_help(root)
    kalmia_probes.record(root/'route',(root/'test.sfc').read_bytes())


if __name__=='__main__':
    worker(*sys.argv[1:])
