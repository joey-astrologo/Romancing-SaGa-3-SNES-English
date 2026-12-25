"""Cold routes and both shortcut buttons on both translated bow rows."""
from concurrent.futures import ThreadPoolExecutor
from . import chive_commands as m
from .remaster import check

HEROES=('ellen','sarah','thomas')
BOW=138895
BACK={'volley':(2,10),'break':(3,11),'volleyflee':(2,11),'breakdefend':(3,10)}
walk=m.c.q.walk


def inputs(case):
    if case in HEROES:
        keys,shots=m.c.parent.route(case)
        return keys,sorted({*shots,len(keys)}|({BOW} if case=='ellen'else set())),None
    row,key=BACK[case]
    keys=m.c.parent.route('ellen')[0][:BOW]
    keys+=b''.join(bytes([k])*4+b'\xff'*56 for k in [5]*row+[key,0])
    return keys[:-17],[len(keys)-77,len(keys)-17],m.fifth.m.snapshot()


def record(root=m.ROOT):
    base=m.image()
    cart=m.build(base)
    check(m.r.sha(cart)==m.SHA,'Different wide bow trial')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(6)as pool:
        jobs=[]
        for case in (*HEROES,*BACK):
            keys,shots,state=inputs(case)
            for side,img in [('trial',cart),('control',base)]:
                jobs.append(pool.submit(walk.capture,root/case/side,img,keys,shots,state=state))
        for job in jobs:
            job.result()


if __name__=='__main__':
    record()


def clocks(root=m.ROOT):
    from . import caper_clock
    base=m.image()
    caper_clock.record_pair(root/'mesen',base,m.build(base))


def appearances(root=m.ROOT):
    """Find the third row in Caraway's unmodified panel survey."""
    path=m.c.ROOT/'survey/ellen'
    check((path/'field.tsv').read_bytes()==(root/'ellen/control/field.tsv').read_bytes(),
          'Different Ellen survey')
    ticks=[]
    for line in (path/'survey.tsv').read_text().splitlines():
        fields=line.split()
        if fields[3]=='7' and fields[6]=='3' and fields[7].endswith('2c'):
            ticks.append(int(fields[0])-2)
    check(len(ticks)==20,'Different bow survey')
    return ticks


def panels(root=m.ROOT):
    # Restore a checkpoint before each draw and match the entire excerpt
    # to the corresponding power-on recording. Keep these out of its total.
    base=m.image()
    cart=m.build(base)
    keys=inputs('ellen')[0]
    with ThreadPoolExecutor(6)as pool:
        jobs=[]
        for t in appearances(root):
            state=root.parent/'states/ellen'/f's{t-13}.bin'
            for side,img in [('control',base),('trial',cart)]:
                out=root/'panels'/str(t)/side
                jobs.append(pool.submit(walk.capture,out,img,keys[:t+20],state=state))
        for job in jobs:
            job.result()


def checkpoints(root=m.ROOT):
    """Recreate the local pre-menu states from the matching Caraway survey."""
    from collections import defaultdict
    jobs=defaultdict(list)
    for t in appearances(root):
        start=t-13
        jobs[2000+10000*((start-2000)//10000)].append(start)
    folder=root.parent/'states/ellen'
    keys=inputs('ellen')[0]
    def save(item):
        lo,ticks=item
        path=folder/f'prep{lo}'
        walk.capture(path,m.c.image(),keys[:max(ticks)+8],
                     state=m.c.ROOT/'survey/ellen'/f's{lo}.bin',checkpoints=ticks)
        for n in ticks:
            data=(path/f's{n}.bin').read_bytes()
            target=folder/f's{n}.bin'
            if target.exists():
                check(target.read_bytes()==data,'Different local checkpoint')
            else:
                with target.open('xb')as f:
                    f.write(data)
    with ThreadPoolExecutor(5)as pool:
        list(pool.map(save,jobs.items()))
