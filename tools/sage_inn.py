"""Protect the ordinary number path from changes to the bedroom name reader."""
from . import sage as s
from .remaster import check


def verify():
    old,trial,aligned=s.t.ALIGNED,s.TIMED,s.FINAL
    totals={}
    for key,start in [('inn/1',19869),('party/short',22580)]:
        for path,sha in [(old,s.t.TUNED),(trial,s.PREVIOUS),(aligned,s.SHA)]:
            check((path/key/'sha256.txt').read_text().strip()==sha,'Wrong inn image')
        before,rejected,after=[(path/key/'field.tsv').read_bytes()for path in (old,trial,aligned)]
        check(before==after,'Inn timing differs from Thyme')
        a,b=[x.splitlines()for x in (before,rejected)]
        check(len(a)==len(b),'Short inn recording')
        ticks=[]
        cursor=[]
        for x,y in zip(a,b):
            if x==y:
                continue
            u,v=x.split(),y.split()
            check(u[:5]+u[6:12]+u[13:]==v[:5]+v[6:12]+v[13:],'Uncharacterized inn change')
            tick=int(u[0])
            if u[5]!=v[5]:
                cursor.append(tick)
            ticks.append(tick)
        check(ticks[0]==start and cursor==([22597,22605]if key=='party/short'else []),
              'Unexpected rejected inn timing')
        totals[key]=dict(frames=len(a),first=start,changed=len(ticks),cursor=cursor)
    return totals
