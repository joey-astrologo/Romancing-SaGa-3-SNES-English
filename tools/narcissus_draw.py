"""Assisted one-command returns following L and B."""
from concurrent.futures import ThreadPoolExecutor
from . import narcissus as n, jasmine_draw as j
from .remaster import check
k=j.k


def fixtures():
    result={}
    rows={}
    for key,ids in [('third',(2,3,4)),('second',(2,3,4,5)),('short',(10,11,12)),('before',(6,8)),('after',(6,7,9))]:
        for i in ids:
            src,actor,origin,width,_,_,length,_=n.j.p.f.META[i]
            if key=='third':
                actor=0x155b
            tag=key+chr(97+(origin-1028)//512)
            rows[tag]=i
            result[tag]=(src,actor,origin,width,length,0xb4a,0xfd)
    for name,column,value in [('owner',1,0x153d),('bank',6,0x7f),('width',3,8),('origin',2,0x604),
                               ('event',5,0xb4b),('size',4,10),('alias',0,0x510)]:
        row=list(result['seconda'])
        row[column]=value
        result[name]=tuple(row)
    return result,rows


CASES,ROWS=fixtures()


def replay(root,base,trial,selected=None):
    opts=CASES
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for side,img in [('control',base),('trial',trial)]:
            where=root/side
            where.mkdir(parents=True)
            (where/'start.mss').write_bytes((k.center.CONTROL/'start.mss').read_bytes())
            (where/'cases.tsv').write_text(''.join(name+''.join(f' {value:X}'for value in row)+'\n'for name,row in opts.items()))
            jobs.extend(pool.submit(k.spell_menu.capture,where/name,img,script='narcissus.lua',last=10750)for name in selected or opts)
        for job in jobs:
            job.result()

def verify(root,control,trial):
    clocks={}
    left,right=root/'control',root/'trial'
    for folder in (left,right):
        check((folder/'start.mss').read_bytes()==(k.center.CONTROL/'start.mss').read_bytes() and
              (folder/'cases.tsv').read_text()==''.join(name+''.join(f' {v:X}'for v in row)+'\n'for name,row in CASES.items()),
              'Changed fixtures')
    for key,(src,actor,origin,width,length,event,bank)in CASES.items():
        paths=left/key,right/key
        for folder,digest in zip(paths,(control,trial)):
            check((folder/'sha256.txt').read_text().strip()==digest,'Changed ROM')
        x,y=([(row.split())for row in (folder/'draw.tsv').read_text().splitlines()]for folder in paths)
        check(len(x)==len(y)==2 and x[0]==y[0] and x[0][1:8]==['5E6963',f'{bank:02X}{src:04X}',f'{origin:04X}',
              f'{width:04X}',f'{actor:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],'Changed call '+key)
        a,b=x[-1],y[-1]
        check(a[1]=='5E6967' and a[:12]+a[14:]==b[:12]+b[14:],'Changed return '+key)
        clocks[key]=[int(b[i])-int(a[i])for i in (12,13)]
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Changed draw input')
        expect=bytearray((paths[0]/'after.bin').read_bytes())
        if key in ROWS:
            _,_,_,_,title,_,_,m=n.j.p.f.META[ROWS[key]]
            mask=n.j.p.f.mask(title,width,m)
            for i in range(2):
                pos=48+2*(origin-0x404)+512*i
                expect[pos:pos+m]=mask[i*m:i*m+m]
        check(len(expect)==5120 and expect==(paths[1]/'after.bin').read_bytes(),'Changed mask or surroundings '+key)
    return clocks
