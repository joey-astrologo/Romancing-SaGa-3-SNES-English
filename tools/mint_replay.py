"""Bow menus reached with the regular controller recordings and shortcuts."""
from concurrent.futures import ThreadPoolExecutor
from . import mint_commands as m,chive_replay as prior
from .remaster import check

walk=prior.walk
root=m.ROOT/'final'
HEROES=prior.HEROES
R,W='Rapid Volley','Shadow Weave'
UP={1:R,2:W}
DOWN={1:W,2:R}
PANELS={'sarah':{16283:{1:R},23691:UP,119971:UP,144306:UP},
        'ellen':{20453:DOWN,138800:DOWN},'thomas':{}}
BACK={'single':('sarah',16283,1,10),'upperguard':('sarah',23691,1,10),'lower':('sarah',23691,2,10),
      'shadow':('ellen',20453,1,10),'volleyguard':('ellen',20453,2,10),'redraw':('ellen',138800,2,10),
      'lpass':('ellen',138800,1,11),'rpass':('ellen',138800,2,11),
      'upass':('sarah',119971,1,11),'dpass':('sarah',119971,2,11)}


def inputs(case):
    if case in HEROES:
        keys,shots,_=prior.inputs(case)
        return keys,sorted(set(shots)|set(PANELS[case])),None
    hero,at,row,button=BACK[case]
    keys=m.c.parent.route(hero)[0][:at]
    keys+=b''.join(bytes([k])*4+b'\xff'*56 for k in [5]*row+[button,0])
    lo=2000+10000*((at-2000)//10000)
    state=m.c.ROOT/'survey'/hero/f's{lo}.bin'
    return keys[:-17],[len(keys)-77,len(keys)-17],state


def record(folder=root):
    base=m.image()
    trial=m.build(base)
    check(m.r.sha(trial)==m.SHA,'Changed Mint image')
    folder.mkdir(parents=True)
    (folder/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(6)as pool:
        jobs=[]
        for case in (*HEROES,*BACK):
            keys,shots,state=inputs(case)
            for side,img in [('control',base),('trial',trial)]:
                jobs.append(pool.submit(walk.capture,folder/case/side,img,keys,shots,state=state))
        for job in jobs:
            job.result()


if __name__=='__main__':
    record()


EXTRA=('repeatwidth','repeatorigin','repeatlength','repeatrow','swap','late','repeatupper','fourbow','wrongbow','wrongweave','wrongvolley','repeatweave','repeatvolley','widemagic','skillmagic')
ALIASES={'repeatupper':'uppervolley','repeatweave':'lower','repeatvolley':'volley','smallweave':'weave'}


def clocks(folder=root):
    from . import caper_clock
    base=m.image()
    caper_clock.record_pair(folder/'mesen',base,m.build(base),extra=EXTRA)


def visits(hero):
    # The abbreviated pointers in the survey can be in the middle of
    # reading a kana. Use the entire observed range for Rapid Volley.
    check(hero in ('sarah','ellen'),'Unknown bow route')
    result={}
    for line in (m.c.ROOT/'survey'/hero/'survey.tsv').read_text().splitlines():
        x=line.split()
        if x[3]!='5' or not x[8].startswith('04')or x[7]not in ('de2c','e12c','e32c'):
            continue
        check(x[6]==('1'if hero=='sarah'else '2'),'Unseen volley order')
        t=int(x[0])
        result[t]=DOWN if hero=='ellen' else ({1:R} if t<23674 else UP)
    check(len(result)==(63 if hero=='ellen'else 49),'Changed bow survey')
    return result


def checkpoints(folder=m.ROOT/'states'):
    from collections import defaultdict
    jobs=defaultdict(list)
    for h in ('sarah','ellen'):
        for t in visits(h):
            start=t-12
            jobs[h,2000+10000*((start-2000)//10000)].append(start)
    base=m.image()
    def prepare(job):
        (h,lo),selected=job
        dest=folder/h
        out=dest/f'prep{lo}'
        keys=m.c.parent.route(h)[0]
        walk.capture(out,base,keys[:max(selected)+1],state=m.c.ROOT/'survey'/h/f's{lo}.bin',
                     checkpoints=selected)
        for start in selected:
            with (dest/f's{start}.bin').open('xb')as f:
                f.write((out/f's{start}.bin').read_bytes())
    with ThreadPoolExecutor(5)as pool:
        list(pool.map(prepare,jobs.items()))


def panels(folder=root):
    base=m.image()
    cart=m.build(base)
    check(m.r.sha(cart)==m.SHA,'Wrong menu trial')
    with ThreadPoolExecutor(5)as pool:
        jobs=[]
        for hero in ('sarah','ellen'):
            keys=m.c.parent.route(hero)[0]
            for t in visits(hero):
                state=m.ROOT/'states'/hero/f's{t-12}.bin'
                for side,img in [('control',base),('trial',cart)]:
                    out=folder/'visits'/hero/str(t)/side
                    jobs.append(pool.submit(walk.capture,out,img,keys[:t+18],state=state))
        for job in jobs:
            job.result()
