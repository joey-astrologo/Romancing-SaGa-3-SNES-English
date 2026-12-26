"""Replay the natural unarmed rows, then probe individual command requests."""
from concurrent.futures import ThreadPoolExecutor
from . import buckthorn_arms as m
from .remaster import check

t,r=m.t,m.r
u=t.u
CUT=146280
BRANCH=(11,0,5,10,0,4,10,0,7,6)
KEYS={'steady':(60,BRANCH),'quick':(16,BRANCH),'attack':(30,(8,)*22),'skill':(30,(5,)+(8,)*21)}
SHOTS={'steady':(145800,146217,146241,146243,146277,146312,146399,146459,146519,146579,146699,146759,146819,146879),
       'quick':(146295,146311,146343,146359,146407,146423,146439),
       'attack':(146277,146379,146479,146579,146679,146779,146879,146939),
       'skill':(146309,146399,146499,146599,146699,146799,146899,146939)}


def buttons(key):
    n,press=KEYS[key]
    return u.buttons('steady')[:CUT]+b''.join(bytes([v])*4+b'\xff'*(n-4) for v in press)


def samples(key):
    n,press=KEYS[key]
    return sorted({u.START+110,146217,*range(146228,146243),146280,
                   *(CUT+n*i-1 for i in range(1,len(press)+1)),
                   *(CUT+n*i+2 for i in range(len(press)))})


def side(folder,img):
    tape,shots=u.visit.plan('walk')
    u.visit.walk.capture(folder/'walk',img,tape,shots,state=u.visit.u.STATE,checkpoints=[u.START])
    for key in KEYS:
        keys=buttons(key)
        u.c.u.clip(folder/key,img,folder/f'walk/s{u.START}.bin',stop=len(keys),keys=keys,
                   shots=(),samples=samples(key))


def record(root,base,trial):
    check(m.apply(base)==trial,'Not the paired unarmed revision')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,root/s,img)for s,img in zip(u.SIDES,(base,trial))]
        for job in jobs:
            job.result()


def cases(restore):
    old=u.cases(restore)
    group={name:old[name]for name in ('broad','moulin','rouge','slicepalace','artsquare','arthighbyte')if name in old}
    group.update(t.e.EXTRA)
    group.update(eyepre=(0x2856,0x153d,0x604,4,10,0x4a1,0xfd),
                 eyeparry=(0x2856,0x153d,0x604,7,10,0x4a1,0xfd))
    for i,name in enumerate(('punch','eye')):
        row=(m.SRC[i],0x153d,0x404+i*512,4,10,0x4a1,0xfd)
        group[name]=row
        for suffix,index,value in [('alias',5,0x1a1),('forest',5,0x84e),('street',5,0xb44),
                                   ('palace',5,0xb4a),('two',2,0x804),('length',4,8),('wide',3,7),
                                   ('bank',6,0x7f),('owner',1,0x155b)]:
            group[name+suffix]=(*row[:index],value,*row[index+1:])
    return group


def text(rows):
    return ''.join(key+''.join(f' {v:X}'for v in row)+'\n' for key,row in rows.items())


def assisted(root,base,trial,workers=2):
    check(m.apply(base)==trial,'Wrong pair')
    helper=u.c.m.j.k
    for restore,mode in enumerate(('initial','restore')):
        rows=cases(restore)
        for label,img in zip(u.SIDES,(base,trial)):
            folder=root/'probes'/mode/label
            folder.mkdir(parents=True)
            (folder/'start.mss').write_bytes((helper.center.CONTROL/'start.mss').read_bytes())
            (folder/'cases.tsv').write_text(text(rows))
            with ThreadPoolExecutor(workers)as pool:
                jobs=[]
                for key in rows:
                    script='buckthorn_arms.lua' if key.startswith('punch') else 'narcissus.lua'if restore else 'peony.lua'
                    jobs.append(pool.submit(helper.spell_menu.capture,folder/key,img,script=script,last=10750))
                for job in jobs:
                    job.result()

ENTRY=145660
ONSET=tuple(range(145667,145680))+(145681,145715,145748,145768,145790)
def entry(root,base,trial):
    check(m.apply(base)==trial,'Unrelated initial list')
    tape=u.visit.plan('walk')[0]
    for label,img in zip(u.SIDES,(base,trial)):
        folder=root/label
        u.visit.walk.capture(folder/'approach',img,tape[:ENTRY+3],[],state=u.visit.u.STATE,checkpoints=[ENTRY])
        u.c.u.clip(folder/'entry',img,folder/f'approach/s{ENTRY}.bin',stop=len(tape),keys=tape,
                   shots=(),samples=ONSET)
