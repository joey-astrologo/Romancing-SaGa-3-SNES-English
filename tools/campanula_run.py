"""Controller-only sword menus and rapid shortcuts, plus isolated draw probes."""
from concurrent.futures import ThreadPoolExecutor
from . import dianthus as parent, daphne_run as u, crocus_sisters_run as sister, oleander_draw as m
from .remaster import check

r=parent.r
ROOT=r.WORK/'campanula'
SIDES=('base','trial')
WINDOWS=((39034,26),(40834,26),(42424,26),(44104,32),(45364,28),(47254,26),(48904,32),(50464,28),
         (51994,28),(56394,32),(59364,32),(63634,27),(81574,32),(89824,32),(91294,32),(95014,32),
         (101524,26),(103174,32))
CUTS=tuple(t-12 for t,_ in WINDOWS)
BRANCHES={'steady':(60,(5,5,10,0,5,11,0)),'fast':(16,(5,5,10,0,5,11,0)),
          'reopen':(60,(7,6,5,5,11,0,5,10,0))}
ANCHOR=39043
PREVIOUS=('sarah','ellen')


def keys(tape,name):
    delay,steps=BRANCHES[name]
    data=tape[:ANCHOR]+b''.join(bytes([btn])*4+b'\xff'*(delay-4)for btn in steps)+b'\xff'*15
    return data,list(range(ANCHOR+delay-2,ANCHOR+delay*len(steps),delay))


def clips(path,img,tape):
    for start in CUTS:
        u.clip(path/str(start),img,path/f'cold/s{start}.bin',stop=start+72,keys=tape,
               shots=(),samples=[start+j for j in (10,11,12,13,14,15,16,17,23,46,65)])
    for key in BRANCHES:
        data,ticks=keys(tape,key)
        u.clip(path/key,img,path/f'cold/s{CUTS[0]}.bin',stop=len(data),keys=data,shots=(),samples=ticks)


def record(root,base,trial,tape=None,shots=None,*,previous=True):
    if tape is None:
        tape,shots=parent.f.cold_inputs()
    root.mkdir(parents=True)
    def run(side,img):
        path=root/side
        u.g.capture(path/'cold',img,tape,shots,checkpoints=[*CUTS,153960])
        clips(path,img,tape)
        if previous:
            for hero in PREVIOUS:
                sister.c.capture(path/hero,img,sister.s.approach(hero)[:65001],checkpoints=[22000,29000])
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run,s,cart)for s,cart in zip(SIDES,(base,trial))]
        for job in jobs:
            job.result()


def cases(restore):
    cases=dict(
        slice=(0x2874,0x154c,0x804,5,10,0xb3e,0xfd),
        art=(0x286a,0x154c,0xa04,5,10,0xb3e,0xfd),
        street=(0x286a,0x153d,0x804,5,10,0xb49,0xfd),
        passlist=(0x286a,0x153d,0x804,5,10,0xb44,0xfd),
        earlier=(0x286a,0x153d,0x804,5,10,0x84e,0xfd),
        four=(0x2874,0x154c,0x804,4,10,0x84e,0xfd),
        seven=(0x2856,0x153d,0x604,7,10,0x84e,0xfd),
        nine=(0x2856,0x153d,0x604,9,10,0x84e,0xfd),
        brother=(0x2cde,0x154c,0x804,5,10,0x84e,0xfd),
        over=(0x2ce8,0x154c,0x804,5,10,0x84e,0xfd),
        kneeother=(0x2860,0x154c,0xc04,5,10,0x84e,0xfd))
    for key in ('slice','art'):
        row=cases[key]
        for name,i,new in (('otheractor',1,0x153d),('snow',5,0xb44),('prior',5,0x84e),('palace',5,0xb4a),
                           ('square',5,0xb3c),('width',3,4),('wide',3,6),('shift',2,row[2]-512),
                           ('size',4,8),('alias',0,row[0]+256),('falsebank',6,0x7f)):
            cases[key+name]=(*row[:i],new,*row[i+1:])
    cases.update(u.commands(restore))
    cases.update(m.cases())
    return cases


def assisted(root,base,trial,workers=2):
    for mode in ('initial','restore'):
        restore=mode=='restore'
        for name,img in zip(SIDES,(base,trial)):
            m.capture(root/mode/name,img,cases(restore),workers,restore)
