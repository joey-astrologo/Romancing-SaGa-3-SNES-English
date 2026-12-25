"""Replay Julian's existing depth-one returns and Thomas's two new ones."""
from . import cumin_thomas as t,chervil_julian_probe as earlier
from .remaster import check

cpu=earlier.cpu


def cases(base,trial):
    rows,_,_=earlier.cases(base,base,1)
    # Move the three artificial 491 misses after the existing hits. Their
    # longer path would put subsequent probes on a different refresh cycle.
    rows.sort(key=lambda x:x[0]==0 and x[1]==0x491 and x[2]!=0xa7b0)
    prior=len(rows)
    limit=int.from_bytes(trial[0x6a33d0:0x6a33d2],'little')
    hits=[]
    for i in (0x6a33e0,0x6a33ea):
        pc,_,end,first,last=t.struct.unpack_from('<5H',trial,i)
        hits.append((0,0x491,limit,pc,end-0xd56d,first,last))
    rows.extend(hits)
    for hit in hits:
        for i in range(1,7):
            altered=list(hit)
            altered[i]+=1
            rows.append(tuple(altered))
    return rows,prior


def capture(folder,base,trial):
    rows,_=cases(base,trial)
    for side,image in [('control',base),('trial',trial)]:
        cpu.capture(folder/side,image,rows)


def verify(folder,base,trial):
    rows,n=cases(base,trial)
    def load(side,cart):
        d=folder/side
        data=[line.split() for line in (d/'cpu.tsv').read_text().splitlines()]
        check((d/'sha256.txt').read_text()==t.r.sha(cart) and (d/'cases.tsv').read_text()==cpu.text(rows)
              and len(data)==len(rows)and all(len(v)==8 and v[0]==str(i+1)and v[6]=='8191'for i,v in enumerate(data)),
              'Wrong name probe')
        return data
    old,new=load('control',base),load('trial',trial)
    for i,(a,b)in enumerate(zip(old,new)):
        if i in (n,n+1):
            check(a[1]=='54212A' and b[1]=='FA5CAC','New name missed')
        elif i<n and not (rows[i][0]==0 and rows[i][1]==0x491 and rows[i][2]!=0xa7b0):
            check(a==b,'Earlier case changed '+str(i))
        else:
            check(a[1]=='54212A' and a[:2]+a[3:]==b[:2]+b[3:],'Wrong rejection '+str(i))
    return dict(existing=n,identical=sum(a==b for a,b in zip(old[:n],new[:n])),new=2,rejected=12)
