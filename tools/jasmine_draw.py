"""Assisted one-draw fixtures sharing the throne checkpoint and peony.lua."""
from concurrent.futures import ThreadPoolExecutor
from . import peony_clock as prior, jasmine as j
from .remaster import check
k=prior.clock.old.k


def cases():
    return {tag+(''if n==0 else 'second'):(src,actor,origin,width,length,0xb4a,0xfd)
            for tag,(src,origin,width,_,_,length,_)in j.ROWS.items()
            for n,actor in enumerate(j.OWNERS)}


def capture(root,b,selected=None,workers=2,*,negative=False):
    opts=controls()if negative else cases()
    root.mkdir(parents=True)
    (root/'start.mss').write_bytes((k.center.CONTROL/'start.mss').read_bytes())
    (root/'cases.tsv').write_text(''.join(name+''.join(f' {value:X}'for value in row)+'\n'for name,row in opts.items()))
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(k.spell_menu.capture,root/name,b,script='peony.lua',last=10600)for name in (selected or opts)]
        for job in jobs:
            job.result()


def steps(root,name):
    return [x.split()for x in (root/name/'draw.tsv').read_text().splitlines()if x.split()[1].startswith('C238')]


def clocks(a,b):
    for name in cases():
        if (b/name/'draw.tsv').exists():
            x,y=[steps(path,name)for path in (a,b)]
            print(name,[(int(v[12])-int(u[12]),int(v[13])-int(u[13]),u[8],v[8])for u,v in zip(x,y)])


def controls():
    old=prior.cases()
    out={tag:old[tag]for tag in ('knee','original','light','snake','alarm','moulin','feint','before')}
    for tag in ('staff','sun'):
        for desc,col,val in (('first',1,0x153d),('bank',6,0x7f),('width',3,7),('other',5,0xb49),
                             ('origin',2,0x0406),('size',4,10 if tag=='staff'else 8)):
            row=list(cases()[tag]);row[col]=val
            out[tag+desc]=tuple(row)
    return out


def verify(root,trial):
    prior_digest=j.PARENT
    clocks={}
    for negative,opts,first,second in [(False,cases(),j.ROOT/'clock/control',root/'draws'),
                                       (True,controls(),j.ROOT/'reject/control',root/'guards')]:
        for directory in (first,second):
            check((directory/'start.mss').read_bytes()==(k.center.CONTROL/'start.mss').read_bytes()and
                  (directory/'cases.tsv').read_text()==''.join(name+''.join(f' {v:X}'for v in row)+'\n'for name,row in opts.items()),
                  'Changed fixture')
        for tag,(ptr,owner,origin,width,length,event,bank)in opts.items():
            src,dst=first/tag,second/tag
            for folder,digest in ((src,prior_digest),(dst,trial)):
                check((folder/'sha256.txt').read_text().strip()==digest,'Unlinked Mesen recording')
            old,new=steps(first,tag),steps(second,tag)
            check(old[0]==new[0]and old[0][2:8]==[f'{bank:02X}{ptr:04X}',f'{origin:04X}',f'{width:04X}',f'{owner:04X}',
                  f'{(origin-0x404)//512:02X}',f'{length:02X}']and
                  len(old)==len(new)==(2 if bank==0x7f else 3),'Changed command '+tag)
            shifts=[]
            for x,y in zip(old[1:],new[1:]):
                check(x[:8]+x[9:12]+x[14:]==y[:8]+y[9:12]+y[14:]and
                      abs(int(x[13])-int(y[13]))<=int(negative),'Changed return frame, phase or parameters '+tag)
                if negative:
                    check(x[8]==y[8],'Changed rejected accumulator')
                else:
                    low=tag.replace('second','')
                    high={'staff':'8A','crush':'8E','heal':'92','strike':'97','sun':'8A'}[low]
                    early=y[1]=='C23813'
                    check(x[8]==high+('FD'if early else '00')and y[8]==('0404'if early else '0400'),
                          'Changed command scratch')
                shifts.append(int(y[12])-int(x[12]))
            clocks[tag]=shifts
            check((src/'before.bin').read_bytes()==(dst/'before.bin').read_bytes(),'Changed staging input')
            expect=bytearray((src/'after.bin').read_bytes())
            if not negative:
                row=j.ROWS[tag.replace('second','')]
                n=row[-1]
                data=j.p.f.mask(row[3],width,n)
                for i in range(2):
                    pos=48+2*(origin-0x404)+512*i
                    expect[pos:pos+n]=data[i*n:i*n+n]
            check(len(expect)==5120 and expect==(dst/'after.bin').read_bytes(),'Wrong transfer '+tag)
    return clocks
