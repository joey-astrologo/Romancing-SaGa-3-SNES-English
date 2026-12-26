"""Test command owners, source aliases, geometry, timing and transfer boundaries."""
from concurrent.futures import ThreadPoolExecutor
from . import peony as q, caper_clock as clock
from .remaster import check

ROOT=q.FINAL/'draws'
ORIGINAL=('knee','moon','original','light','oldsnake','feint','before','blunt','moulin','learned','after','speed','alarm')


def cases():
    result={}
    for name,(ptr,actor,origin,width,_,_,size,_)in zip(ORIGINAL,q.f.META):
        result[name]=(ptr,actor,origin,width,size,0xb4a,0xfd)
    for title,old in (('estoc','original'),('snake','oldsnake')):
        row=list(result[old])
        row[1]=0x155b
        result[title]=tuple(row)
        for suffix,i,v in [('first',1,0x153d),('width',3,8),('offset',2,row[2]+2),('other',5,0xb49),
                           ('length',4,18-row[4]),('alias',0,row[0]+256),('bank',6,0x7f)]:
            new=row.copy()
            new[i]=v
            result[title+suffix]=tuple(new)
    return result


def settings():
    return ''.join(name+''.join(f' {v:X}'for v in row)+'\n'for name,row in cases().items())


def record(root=ROOT,selected=None,**kwargs):
    k=clock.old.k
    base=q.parent()
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for side,cart in [('control',base),('trial',q.build(base,**kwargs))]:
            d=root/side
            d.mkdir(parents=True)
            (d/'start.mss').write_bytes((k.center.CONTROL/'start.mss').read_bytes())
            (d/'cases.tsv').write_text(settings())
            for name in selected or cases():
                jobs.append(pool.submit(k.spell_menu.capture,d/name,cart,script='peony.lua',last=10600))
        for job in jobs:
            job.result()


DELTAS={'estoc':(-10,-22),'snake':(-50,-50),'estocfirst':(338,338),'estocwidth':(338,338),
        'estocoffset':(568,566),'estoclength':(560,554),'snakefirst':(450,404),'snakewidth':(450,404),
        'snakeoffset':(670,562),'snakelength':(450,394)}


def verify(root=ROOT):
    stamps={}
    for side in ('control','trial'):
        d=root/side
        check((d/'cases.tsv').read_text()==settings()and
              (d/'start.mss').read_bytes()==(clock.old.k.center.CONTROL/'start.mss').read_bytes(),'Wrong fixture')
    for case,(src,owner,origin,width,size,_,bank)in cases().items():
        dirs=[root/k/case for k in ('control','trial')]
        logs=[]
        for d,digest in zip(dirs,(q.PARENT,q.SHA)):
            check((d/'sha256.txt').read_text().strip()==digest,'Wrong clock image')
            rows=[line.split()for line in (d/'draw.tsv').read_text().splitlines()]
            pcs=[v[1]for v in rows]
            check(all(len(v)==15 for v in rows)and pcs.count('FEAADA')==1 and pcs.count('688600')==1,
                  'Missing throne draw')
            steps=[v for v in rows if v[1].startswith('C238')]
            check([v[1]for v in steps]==['C2380F','C23813']+(['C23817']if bank==0xfd else [])and
                  steps[0][2:8]==[f'{bank:02X}{src:04X}',f'{origin:04X}',f'{width:04X}',f'{owner:04X}',
                                  f'{(origin-0x404)//512:02X}',f'{size:02X}'],'Wrong test input '+case)
            logs.append(steps)
        a,b=dirs
        check((a/'before.bin').read_bytes()==(b/'before.bin').read_bytes(),'Changed initial tiles')
        expected=bytearray((a/'after.bin').read_bytes())
        actual=(b/'after.bin').read_bytes()
        check(len(expected)==len(actual)==5120,'Incomplete title buffer')
        hit=case in ('estoc','snake')
        if hit:
            row=q.f.META[2 if case=='estoc'else 4]
            n=row[-1]
            tile=q.f.mask(row[4],width,n)
            for i in range(2):
                at=48+2*(origin-0x404)+512*i
                expected[at:at+n]=tile[i*n:i*n+n]
        check(expected==actual,'Different staged tiles '+case)
        old,new=logs
        check(old[0]==new[0],'Different caller')
        for index,(x,y)in enumerate(zip(old[1:],new[1:])):
            check(x[:8]+x[9:12]+x[14:]==y[:8]+y[9:12]+y[14:] and
                  abs(int(y[13])-int(x[13]))<=(0 if hit else 1),'Wrong return '+case)
            if hit:
                # The prior and new renderers leave different temporary A
                # values. The following postprocessor returns zero in A8.
                before='8AFD'if case=='estoc'else '93FD'
                check((x[8],y[8])==((before,'0404')if index==0 else(before[:2]+'00','0400')),
                      'Unexpected accumulator')
            else:
                check(x[8]==y[8],'Wrong fallback accumulator')
        clocks=[int(y[12])-int(x[12])for x,y in zip(old[1:],new[1:])]
        check(clocks==list(DELTAS.get(case,(0,)*len(clocks))),'Different clocks '+case)
        stamps[case]=clocks
    return stamps
