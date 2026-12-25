"""Follow the Pidona Jewel purchase through the invitation and upstairs transfer."""
from pathlib import Path
import sys
from unittest.mock import patch
from . import nutmeg as n
from .remaster import check

q,r=n.clue,n.r
EXTRA=(34785,34950,35400,35600,35900)
STEPS=((34725,4,'d'),(34800,4,'a'),(35010,4,'a'))


def worker(digest,checkpoint,observe=None):
    shots=q.shots('clue')+list(EXTRA)
    previous=q.keys
    def buttons(tick,old,mode):
        if observe:
            observe(tick)
        if tick<=34700:
            return previous(tick,old,mode)
        return next((q.street.port.ferry.PAD[k] for t,length,k in STEPS if t<=tick<t+length),None)
    with patch.object(q,'keys',buttons),patch.object(q,'shots',lambda _:shots),patch.object(q,'STATES',q.STATES+EXTRA):
        q.worker(digest,'clue',checkpoint)


if __name__=='__main__':
    worker(*sys.argv[1:])


def record(root=n.ROOT):
    from concurrent.futures import ThreadPoolExecutor
    checkpoint=root/'clue/edit/cold/entry.bin'
    def run(side,key):
        image=n.read(key,root)
        q.g.h._capture(root/'through'/side,image,r.sha(image),str(checkpoint.resolve()),
                       module='tools.pidona_stay')
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(run,'base','no-rooms'),pool.submit(run,'edit','test')]
        for job in jobs:
            job.result()


def verify(root=n.ROOT):
    """Only Thomas's prerequisite is supplied. Inspect the complete progression byte."""
    import json
    dirs=[root/'through'/k for k in ('base','edit')]
    cases=[]
    for d,key in zip(dirs,('no-rooms','test')):
        check((d/'sha256.txt').read_text().strip()==n.DIGESTS[key],'Wrong jewel route')
        core=json.loads((d/'core.json').read_text())
        check(core['core']=='Snes9x' and core['frames']==35900-q.ENTRY and
              core['captures']=={str(t-q.ENTRY):f't{t}' for t in q.shots('clue')+list(EXTRA) if t>q.ENTRY},
              'Missing jewel captures')
        rows=[x.split() for x in (d/'field.tsv').read_text().splitlines()]
        check(len(rows)==35900-q.ENTRY and all(int(row[0])==t and len(row)==15 for t,row in enumerate(rows,q.ENTRY)),
              'Incomplete return to the inn')
        check([(int(x[0]),x[1]) for i,x in enumerate(rows) if int(x[0])>34200 and x[1]!=rows[i-1][1]]==
              [(34271,'86B'),(34274,'881'),(34285,'86C'),(34808,'87E'),(35126,'885'),(35138,'880')]
              and all(int(x[7])==int(i<35571) for i,x in enumerate(rows[34271-q.ENTRY:],34271))
              and rows[-1][2:5]==['305','104','168'],'Changed upstairs route')
        for t in range(34701,35901):
            expected=next((q.street.port.ferry.PAD[k] for start,size,k in STEPS if start<=t<start+size),None)
            check(rows[t-q.ENTRY-1][14]==str(expected),'Different inn choice')
        states=[]
        for t in q.STATES+EXTRA:
            mem=(d/f'w{t}.bin').read_bytes()
            stage=0 if t==29158 else 0x40+int(t>=31405)+int(t>=33425)+int(t>=35400)
            check(len(mem)==131072 and r.sha(mem)==rows[t-q.ENTRY-1][12] and
                  mem[0xf4c5]==stage and mem[0xf483]==(0 if t==29158 else 12)
                  and int.from_bytes(mem[0xf31a:0xf31c],'little')==(2100 if t<32953 else 1600),
                  'Wrong jewel expense or flags')
            states.append(mem[0xef30:0x10000])
        cases.append((rows,states))
    (left,a),(right,b)=cases
    check(a==b and left[:34285-q.ENTRY]==right[:34285-q.ENTRY] and
          (dirs[1]/'field.tsv').read_bytes().startswith((root/'clue/edit/clue/field.tsv').read_bytes())
          and all(x[:5]+x[7:8]+x[10:12]+x[13:]==y[:5]+y[7:8]+y[10:12]+y[13:] for x,y in zip(left,right)),
          'Changed jewel playthrough')
    for t,shot in [(34785,'choice'),(34950,'reply')]:
        check(n.rooms.p.fare_ink(dirs[1]/f't{t}.png')==n.rooms.p.fare_ink(root/'rooms/edit/free'/(shot+'.png')),
              'Different free room lettering')
    for t in EXTRA[2:]:
        check((dirs[0]/f't{t}.png').read_bytes()==(dirs[1]/f't{t}.png').read_bytes(),'Different upstairs view')
    return dict(frames=len(right),release=35571,paid=500,balance=1600,flags=[0,64,65,66,67],
                prerequisite='33=C',snapshots=len(a))
