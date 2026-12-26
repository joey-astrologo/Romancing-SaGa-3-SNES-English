"""Cave fork, controller-only branches and one-shot Mesen checks."""
from concurrent.futures import ThreadPoolExecutor
from . import balsam as m, campanula_run as c, larkspur_rescue_run as visit
from .remaster import check

r=m.r
SIDES=('base','trial')
SHA='2b517475ca5330a675ee5bc9e060113faa23200b4d0790053d85f82c7983b45d'
PROOF=m.ROOT/'proof'
START=145680
CUT=145800
KEYS={'steady':(60,(4,10,0,11,0,6,7,7,6)),
      'quick':(16,(4,11,0,10,0,5,10,0,4,6,7)),
      'strike':(30,(4,)+(8,)*18)}
TICKS=(145748,145767,145768,145769,145770,145771,145772,145773,145774,145775,145782,145789,145800)


def buttons(name):
    tape=visit.plan('walk')[0]
    check(len(tape)==CUT,'Unexpected sword list')
    gap,presses=KEYS[name]
    return tape+b''.join(bytes([n])*4+b'\xff'*(gap-4)for n in presses)


def samples(name):
    step,keys=KEYS[name]
    return [*TICKS,*[CUT+step*i-3 for i in range(1,len(keys)+1)]]


def side(folder,img):
    tape,shots=visit.plan('walk')
    visit.walk.capture(folder/'walk',img,tape,shots,state=visit.u.STATE,checkpoints=[START])
    for key in KEYS:
        keys=buttons(key)
        c.u.clip(folder/key,img,folder/f'walk/s{START}.bin',stop=len(keys),keys=keys,
                 shots=(),samples=samples(key))


def record(root,base,trial):
    check(m.apply(base)==trial,'Wrong sword pair')
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,root/tag,img)for tag,img in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()


def cases(restore):
    row=(0x2c8,0x153d,0x404,7,8,0x4a1,0xfd)
    group=dict(broad=row,blade=(0x308,0x153d,0x404,7,8,0x84e,0xfd),
               long=(0x2c0,0x153d,0x404,4,8,0x4a1,0xfd),hand=(0x370,0x153d,0x404,7,8,0xb44,0xfd),
               sword=(0x2d0,0x153d,0x404,7,8,0x848,0xfd),sevenbow=(0x4a0,0x154c,0x404,7,8,0xb44,0xfd),
               moulin=(0x29c8,0x155b,0x604,8,10,0xb4a,0xfd),rouge=(0x29c8,0x155b,0x804,8,10,0xb4a,0xfd))
    for key,i,v in [('owner',1,0x155b),('origin',2,0x604),('narrow',3,6),('wide',3,8),
                    ('length',4,7),('palace',5,0xb4a),('square',5,0xb3c),('snow',5,0xb44),
                    ('bank',6,0x7f),('highbyte',5,0x1b4a)]:
        group['broad'+key]=(*row[:i],v,*row[i+1:])
    return dict(c.cases(restore),**group)


def assisted(root,base,trial,workers=2):
    check(m.apply(base)==trial,'Wrong sword pair')
    for restore,mode in enumerate(('initial','restore')):
        for tag,img in zip(SIDES,(base,trial)):
            c.m.capture(root/'probes'/mode/tag,img,cases(restore),workers,bool(restore))
