"""Controller tapes and detail clips into the Archfiend Palace."""
import json
from unittest.mock import patch
from . import dogrose as d, gon_run as g, nigella as n, peony_run as p
from .remaster import check
r=d.r
ROOT=r.WORK/'daphne'
BASE='ba167e641f59e38a3c56a3733f5f122b5a9b675cf2f2677cb08d039fc098a35f'
SOURCE=n.FINAL/'muse/walk/trial/s150060.bin'


def parent():
    img=d.apply(n.read())
    check(r.sha(img)==BASE,'Unexpected Dogrose parent')
    return img


def clip(path,img,state=SOURCE,stop=165251,*,keys=None,samples=(),shots=None):
    start=int(state.stem[1:])
    data=(g.inputs()if keys is None else keys)[:stop]
    path.parent.mkdir(exist_ok=True,parents=True)
    target=path.with_suffix('.keys')
    with target.open('xb')as out:
        out.write(data)
    opts=dict(lo=start,state=str(state.resolve()),shots=[t for t in (g.SHOTS if shots is None else shots) if start<t<stop]+[stop],
              ram=[],checkpoints=samples,sha=r.sha(data))
    g.c.road.g.h._capture(path,img,r.sha(img),str(target.resolve()),json.dumps(opts),module='tools.daphne_run')


if __name__=='__main__':
    import sys
    settings=json.loads(sys.argv[3])
    func=p.t.walk.worker
    def worker(*args,**options):
        return func(*args,decode=g.decode,**options)
    with patch.object(p,'LO',settings['lo']),patch.object(p,'END',g.END+1),patch.object(p.t.walk,'worker',worker):
        p.worker(*sys.argv[1:])

SIDES=('base','trial')
FINAL=ROOT/'proof'
TIMES=(154040,154099,154157,156040,156103,156124,157415,157507,157535,161039,161131,161159,
       162248,163051,163103,163591,163643)
PROBE=tuple(sorted({n+k for n in TIMES for k in (-6,-3,-1,3,11,64)}|{154230,155470,157360,158900,164900}))
AT=(150060,153960,155470,159088,164900,169770)


def alternate(tape=None):
    intro=g.inputs()if tape is None else tape
    return intro[:154106]+b''.join(bytes([v])*4+bytes([255])*56 for v in (5,10,0,8,0,10,0,8))


def name_cases():
    from . import daphne as x
    active=x.TARGETS+x.HEADERS
    older=(*d.ACTIVE[4:],*d.v.w.probe.q.MATCH[:5],*d.v.w.probe.q.others()[:8],
           (2,0x0b78,0xfd,0x153d,0x105,2,0xb4a,8),(2,0xb80,0xfd,0x153d,0x105,2,0xb4a,8),
           (2,0x1178,0xfd,0x153d,0x105,7,0xb4a,8),(2,0x1080,0xfd,0x153d,0x105,6,0xb4a,8),
           (2,0x1100,0xfd,0x153d,0x105,6,0xb4a,8))
    wrong=[]
    for row in (active[0],active[4],active[8]):
        for i,v in ((3,0x155b),(4,0x107),(5,row[5]+1),(6,0x1b44),(7,10)):
            wrong.append((*row[:i],v,*row[i+1:]))
    return active+older+tuple(wrong)


def commands(restore):
    from . import oleander_draw as od
    groups=dict(aim=(0x2c2a,0x154c,0x604,6,10,0xb3b,0xfd),aimtwo=(0x2c2a,0x154c,0x604,6,10,0xb44,0xfd),
                aimthree=(0x2c2a,0x154c,0x604,6,10,0x57d,0xfd))
    for key,i,value in (('other',1,0x153d),('event',5,0xb4a),('row',2,0x804),('cells',3,5),
                        ('size',4,8),('bank',6,0x7f),('alias',0,0x2b2a),('otheraim',0,0x30f8)):
        row=groups['aim']
        groups[key]=(*row[:i],value,*row[i+1:])
    groups.update(knee=(0x2860,0x153d,0xa04,5,10,0xb4a,0xfd),
                  ordinary=(0x448,0x154c,0x404,6,8,0xb3b,0xfd))
    if restore:
        groups.update(od.cases())
        groups.update(od.j.cases())
        for i,entry in enumerate(od.o.q.j.p.f.META[2:]):
            src,actor,origin,width,text,slot,length,n=entry
            groups['row'+chr(97+i)]=(src,actor,origin,width,length,0xb4a,0xfd)
    return groups


def controls(root,base,trial,tape=None,shots=None):
    from . import daphne as x
    from concurrent.futures import ThreadPoolExecutor
    check(trial==x.compact(base)or trial==x.apply(base),'Expected isolated overlay')
    if tape is None:
        tape,shots=g.inputs(),g.SHOTS
    check(tape[g.ENTRY:165206]==g.inputs()[g.ENTRY:165206],'Different journey controls')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    def act(side,cart):
        path=root/side
        g.capture(path/'cold',cart,tape,shots,checkpoints=AT,ram=shots)
        clip(path/'battles',cart,path/'cold/s153960.bin',keys=tape,samples=PROBE,shots=shots)
        clip(path/'undo',cart,path/'cold/s153960.bin',stop=len(alternate()),keys=alternate(tape),
             samples=[154106,154174,154260,154328,154399,154415,154515,154580])
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(act,s,cart)for s,cart in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()


def assisted(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    from . import oleander_draw as od, daphne as x
    check(trial==x.compact(base)or trial==x.apply(base),'Expected panel pair')
    def act(side,cart):
        path=root/side
        d.v.w.probe.q.capture(path/'names',cart,name_cases())
        for restore in (False,True):
            od.capture(path/('back'if restore else'primary'),cart,commands(restore),workers=1,restore=restore)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(act,s,cart)for s,cart in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()


def aliases(root,base,trial):
    """Earlier and alternative sources using the low bytes under study."""
    from concurrent.futures import ThreadPoolExecutor
    from . import oleander_draw as od
    def side(tag,cart):
        folder=root/tag
        for undo in (True,False):
            od.capture(folder/('aliases'if undo else'alt'),cart,ALIAS,workers=1,restore=undo)
        d.v.w.probe.q.capture(folder/'recruit',cart,RECRUIT)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,s,cart)for s,cart in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()


ALIAS={label:(src,0x154c,0x604,6,10,0xb44,0xfd)
       for label,src in (('tackle',0x312a),('thunder',0x362a),('moss',0x3b2a),('enemy',0x351c))}
RECRUIT=((1,0x15c8,0xfd,0x154c,0x105,6,0xb44,8),(1,0x1540,0xfd,0x154c,0x105,4,0xb44,8))


def record(root,base,trial,tape=None,shots=None):
    controls(root,base,trial,tape,shots)
    assisted(root,base,trial)
    aliases(root,base,trial)
