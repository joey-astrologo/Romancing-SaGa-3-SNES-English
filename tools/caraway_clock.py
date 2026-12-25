"""Isolate changed and rejected command draws with Mesen."""
from concurrent.futures import ThreadPoolExecutor
import shutil
from . import battle_shortcuts as k, caraway_commands as q
from .remaster import check

ROOT=q.ROOT/'joined'/'mesen'
CASES=('long','id','shadow','knee','fifth','fourth','upper','other','stock','wide','wrong','narrow','invalid','shift','cycle')
HITS=dict(zip(CASES,[(0x4a0,0),(0x2ce8,1),(0x2cd4,2),(0x2860,2),(0x2860,4),(0x2860,3),(0x2cd4,1),(0x2ce8,2)]))


HITS['cycle']=HITS['long']

def record(root=ROOT):
    base=q.walk.image()
    with ThreadPoolExecutor(3)as pool:
        jobs=[]
        for side,cart in [('control',base),('trial',q.build(base))]:
            path=root/side
            path.mkdir(parents=True)
            shutil.copyfile(k.center.CONTROL/'start.mss',path/'start.mss')
            (path/'sha256.txt').write_text(q.r.sha(cart))
            for name in CASES:
                jobs.append(pool.submit(k.spell_menu.capture,path/name,cart,script='caraway_commands.lua',last=10600))
        for j in jobs:
            j.result()


def verify(root=ROOT):
    traces={}
    for side,digest in [('control',q.walk.travel.SHA),('trial',q.SHA)]:
        folder=root/side
        check((folder/'sha256.txt').read_text()==digest and
              (folder/'start.mss').read_bytes()==(k.center.CONTROL/'start.mss').read_bytes(),'Changed Mesen fixture')
    for name in CASES:
        a,b=[root/side/name for side in ('control','trial')]
        def load(folder):
            rows=[line.split()for line in (folder/'draw.tsv').read_text().splitlines()]
            steps=[x for x in rows if x[1].startswith('C238')]
            check([x[1]for x in steps]==['C2380F','C23813','C23817'] and all(len(x)==15 for x in rows)
                  and sum(x[1]=='FEAADA'for x in rows)==1,'Incomplete command draw')
            return steps
        old,new=load(a),load(b)
        check(old[0]==new[0] and all(x[:12]+x[14:]==y[:12]+y[14:] for x,y in zip(old,new)),
              'Different instruction frame, registers or count '+name)
        check((a/'before.bin').read_bytes()==(b/'before.bin').read_bytes(),'Different staging input')
        expected=bytearray((a/'after.bin').read_bytes())
        actual=(b/'after.bin').read_bytes()
        check(len(expected)==len(actual)==5120,'Incomplete staging rows')
        if name in HITS:
            ptr,row=HITS[name]
            check(new[0][2]==f'FD{ptr:04X}' and int(new[0][6],16)==row,'Wrong source or row')
            _,_,_,title,_,n=q.LABELS[ptr]
            raw=q.strips(title,n)
            for i in range(2):
                start=0x30+1024*row+512*i
                expected[start:start+n]=raw[n*i:n*(i+1)]
        check(expected==actual,'Wrong staging bytes '+name)
        clocks=[int(y[12])-int(x[12]) for x,y in zip(old,new)]
        if name in ('stock','wide'):
            check(not any(clocks),'Changed ordinary panel timing')
        traces[name]=clocks
    return traces
