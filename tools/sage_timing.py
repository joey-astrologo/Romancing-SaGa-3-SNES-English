"""Reproduce the wide-name timing difference and the blinking Squall cursor."""
from collections import Counter
from itertools import groupby
import zlib
import json
from .remaster import check
from . import sage as s

r=s.r


def wide(folder,candidate=s.SHA):
    prior=s.t.ALIGNED/'keyboard/camp/sarah/WWWWWWWW'
    def load(root,digest):
        check((root/'sha256.txt').read_text().strip()==digest,'Wrong Sarah image')
        rows=(root/'trace.tsv').read_bytes()
        data=zlib.decompress((root/'states.z').read_bytes())
        lines=[x.split()for x in rows.splitlines()]
        check(len(data)==35930*1283 and [int(x[0])for x in lines]==list(range(1070,37000)),
              'Short Sarah capture')
        return lines,[data[i:i+1283]for i in range(0,len(data),1283)],(r.sha(rows),r.sha(data))
    left,a,x=load(prior,s.t.TUNED)
    right,b,y=load(folder,candidate)
    check(x==('e6c7b6100bfc7e07440ded769e8f67f7c22f15e2cc98200e0236cc888374aeef',
              '2b1261779b6a013b09cc93e2c9cfcdce3b8fa0259e379b566ed2c95b707ce7ab') and
          y==('6d53eb9991429cf7c65895a70a1a5495154c71f1ef6d8545250df26201cd63ff',
              '4c986e3e7bc89669c81aeb0ab7a84a739d1dafc406ff8d719f09e69e12466074'),
          'Unreviewed wide-name recording')
    def steps(stream):
        return [v for v,_ in groupby(stream)]
    def states(series):
        return steps(z[:778]+z[782:1282]for z in series)
    def events(series):
        return steps(z[1:]for z in series)
    def ticks(z):
        h,m,sec,f=z[778:782]
        return f+60*(sec+60*(m+60*h))
    check(states(a)==states(b) and len(states(a))==3447 and events(left)==events(right)
          and len(events(left))==5302,'Different party, RNG, events or movement')
    check(Counter(ticks(v)-ticks(u)for u,v in zip(a,b))=={0:25276,2:7673,1:2950,-1:31},
          'Unexpected clock shift')
    check([(i,u[-1],v[-1])for i,(u,v)in enumerate(zip(a,b),1070)if u[-1]!=v[-1]]==
          [(26460,255,8),(26519,255,8),(26550,8,255)],'Changed advance samples')
    check([next(int(z[0]) for z in seq if z[1]==b'B35')for seq in (left,right)]==[29351,29350],
          'Different camp exit')
    data=json.loads((prior/'core.json').read_bytes())
    for stamp,label in [(26459,'420063'),(26518,'4200d8'),(26563,'42014c')]:
        check(data['captures'].pop(str(stamp))==label,'Different Sarah controls')
        data['captures'][str(stamp-1)]=label
    check(data==json.loads((folder/'core.json').read_bytes()),'Different Sarah captures')
    return prior


def squall(folder,old,new,menu):
    from . import chestnut_spells as c
    root=folder.parent
    control,repeat=root/'squall-control',root/'repeat/ordinary'
    c.compare(old,control,s.t.TUNED)
    c.compare(old,repeat,s.SHA)
    menu.prior(old,repeat,'Squall',yew=True)
    for path in (control,repeat):
        for f in new.iterdir():
            if f.suffix in ('.tsv','.bin','.srm'):
                check(f.read_bytes()==(path/f.name).read_bytes(),'Changed Squall state '+f.name)
    for side,frame,digest in [(new,10591,'8cfc3575351982f8844e887e0a3b29a756510f4b72fe8ef8dc8b9b3e9a095623'),
                              (repeat,10593,'960d4d1d15c3cd11427be208dd049d86ddb9aeb28c5c5bc4bd77c03f80755a93')]:
        image=c.titles.m.art.picture(side/'command.png').tobytes()
        check(r.sha(image)==digest and all(image==c.titles.m.art.picture(control/f'phase{i}.png').tobytes()
              for i in (frame,frame+1)),'Unknown Squall cursor phase')
