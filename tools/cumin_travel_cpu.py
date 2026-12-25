"""Probe the nested name returns independently of the field visits."""
from unittest.mock import patch
from . import cumin_travel as t,chervil_julian_probe as earlier
from .remaster import check

cpu=earlier.cpu


def cases(base,trial):
    rows,n,m=earlier.cases(base,base,2)
    # Keep all previous valid hits ahead of the synthetic misses so that
    # new fallback times cannot change their refresh alignment.
    prior=rows[:n+m]
    valid=[row for row in prior if row[2]!=65535]
    others=[row for row in prior if row[2]==65535]
    rows=valid+[row for row in others if row[1]&0xfb6c]+[row for row in others if not row[1]&0xfb6c]+rows[n+m:]
    count=len(rows)
    hits=[]
    for i in range(8):
        lim=t.struct.unpack_from('<H',trial,0x6a3980+2*(i//4))[0]
        pc,_,end,first,last=t.struct.unpack_from('<5H',trial,0x6a3a00+i*10)
        hits.append((0,0x490+2*(i//4),lim,pc,end-0xd56d,first,last))
    rows.extend(hits)
    for hit in hits:
        for i in range(1,7):
            altered=list(hit)
            altered[i]+=1
            rows.append(tuple(altered))
    # A matching return with the wrong event, including the shared 491 announcement.
    for row in valid[-2:]+hits:
        rows.extend((0,k,*row[2:]) for k in (0x490,0x491,0x492)if k!=row[1])
    return rows,count


def record(root,base,trial):
    rows,_=cases(base,trial)
    with patch.object(cpu,'PROBE',earlier.DEPTH_TWO):
        for key,cart in [('control',base),('trial',trial)]:
            cpu.capture(root/key,earlier.fixture(cart,2),rows)


def verify(root,base,trial):
    rows,n=cases(base,trial)
    def read(side,image):
        folder=root/side
        data=[line.split()for line in (folder/'cpu.tsv').read_text().splitlines()]
        check((folder/'sha256.txt').read_text()==t.r.sha(earlier.fixture(image,2))and
              (folder/'cases.tsv').read_text()==cpu.text(rows)and len(data)==len(rows)and
              all(len(x)==8 and x[0]==str(i+1)and x[6]=='8191'for i,x in enumerate(data)),'Wrong CPU probe')
        return data
    old,new=read('control',base),read('trial',trial)
    check(n==3094 and [x[1]for x in old].count('FA5CAC')==11 and all(x[1]=='FA5CAC'for x in old[:11]),
          'Wrong earlier substitutions')
    for i,(x,y)in enumerate(zip(old,new)):
        if n<=i<n+8:
            check(x[1]=='54212A'and y[1]=='FA5CAC','Missing new name')
        elif i<3051:
            check(x==y,'Changed earlier CPU probe '+str(i))
        else:
            check(x[1]=='54212A'and x[:2]+x[3:]==y[:2]+y[3:],'Wrong fallback '+str(i))
    return dict(prior=n,identical=sum(x==y for x,y in zip(old[:n],new[:n])),earlier_hits=11,
                hits=8,rejected=len(rows)-n-8)
