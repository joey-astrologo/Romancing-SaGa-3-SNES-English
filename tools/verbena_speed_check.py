"""Paired cold, checkpoint and isolated controls for the action title."""
from hashlib import sha256
import json
import os
from . import verbena_speed_run as run
from .remaster import check

v,q=run.v,run.q
c,r=q.p.oc.c,v.r
PINS=('7ce662d3bcdd5b441b9b2a2704bdc71e314f4b0a4ff4e48e9cae4e4faeea9755',
      '218d7385fa789452b60aea53650d1ffa2c4df30afcc004428cdbacfc8a645ef9')
WIDTH=(9,9,9,9,11,9,9,5,5,9,10,8,3,4,4,2,3)
CLOCK=(10,0,0,0,138,220,344,0,0,58,34,0,0,0,0,0,0)
SHOTS=(50473,53132,53149)


def digest(root,tag,*,cpu=()):
    h=sha256()
    for name in ('cold',*run.CASES,*('cpu/'+name for name in cpu)):
        h.update(bytes.fromhex(c.d.digest(root/tag/name)))
    return h.hexdigest()


def linked(root,base,image,pins,*,cpu=()):
    check(image==(root/'test.sfc').read_bytes()and len(pins)==2,'Unlinked image')
    for tag,cart,pin in zip(('control','trial'),(base,image),pins):
        for name in ('cold',*run.CASES,*('cpu/'+name for name in cpu)):
            d=root/tag/name
            check((d/'sha256.txt').read_text().strip()==r.sha(cart),'Different capture')
            check(d.with_suffix('.keys').read_bytes()==run.tape('rush'if name=='cold'else d.name),'Different tape')
        check(digest(root,tag,cpu=cpu)==pin,'Changed observations')
        check(c.c.log(root/tag/'cold','field.tsv')[q.run.FIRST:]==c.c.log(root/tag/'rush','field.tsv'),
              'Different checkpoint route')


def cold(root):
    paths=[root/tag/'cold'for tag in ('control','trial')]
    fields=[c.c.log(d,'field.tsv')for d in paths]
    c.c.equal(*fields)
    check(len(fields[0])==54350 and [i for i,(x,y)in enumerate(zip(*fields))if x!=y]==list(range(53114,53480)),
          'Different timeline')
    for t in (q.run.FIRST,*run.TICKS):
        x,y=[(d/f's{t}.bin').read_bytes()for d in paths]
        check(x[:119]==y[:119]and x[33:37]==b'CPU:' and x[92:96]==b'REG:' and (t!=q.run.FIRST or x==y),
              'Changed CPU state')
    for t in set(run.SAMPLES)|set(run.TICKS)|set(q.run.k.BATTLE):
        x,y=[(d/f'w{t}.bin').read_bytes()for d in paths]
        check(len(x)==len(y)==131072,'Short sample')
        if 53114<=t<53480:
            check(all((0x91d==i or 0x962<=i<=0x975 or 0x9a8<=i<=0x9af or 0x9fa<=i<=0x9fc or
                       0xa77<=i<=0xa93 or 0x1f00<=i<0x2000 or 0x8430<=i<0x8550 or 0x8630<=i<0x8750)
                      for i,(a,b)in enumerate(zip(x,y))if a!=b),'Unrelated RAM')
            if t==53132:
                check(y[0x8430:0x8550]+y[0x8630:0x8750]==v.mask(),'Wrong live title')
        else:
            check(x==y,'Changed before or after action')
    return dict(frames=len(fields[0]),cpu=len(run.TICKS),digest_changes=366)


def draws(root,control,trial):
    dirs=[root/tag/'draws'for tag in ('control','trial')]
    rows=run.inputs()
    logs=[]
    for d,cart in zip(dirs,(control,trial)):
        check((d/'draw/sha256.txt').read_text().strip()==r.sha(cart)and
              (d/'start.mss').read_bytes()==(v.draw.q.k.center.CONTROL/'start.mss').read_bytes() and
              (d/'cases.tsv').read_text()==''.join(' '.join(f'{x:X}'for x in row)+'\n'for row in rows),
              'Changed draw input')
        logs.append(c.c.log(d/'draw','draw.tsv'))
        check(len(logs[-1])==2*len(rows),'Incomplete control set')
    for i,(_,ptr,bank,actor,origin,_,event,length)in enumerate(rows):
        a,b=[log[2*i:2*i+2]for log in logs]
        check(a[0]==b[0]and a[0][:2]==[str(i+1),'C2CC78']and a[0][3:9]==
              [f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}',f'{WIDTH[i]:04X}',f'{actor:04X}',f'{length:02X}']
              and a[0][17]==f'{event:04X}','Changed title request')
        x,y=a[1],b[1]
        check(x[:2]==[str(i+1),'C2CC7C']and x[:14]+x[15:]==y[:14]+y[15:]and
              int(y[14])-int(x[14])==CLOCK[i],'Changed title return')
        for pc in ('C2CC78','C2CC7C'):
            x,y=[(d/'draw'/f'{i+1}-{pc}.bin').read_bytes()for d in dirs]
            if i==0 and pc=='C2CC7C':
                x=x[:0x230]+v.mask()[:288]+x[0x350:0x430]+v.mask()[288:]+x[0x550:]
            check(len(x)==14336 and x==y,'Wrong title buffer')
    return dict(calls=len(rows),clocks=list(CLOCK))


def paint(old,new):
    ink=v.q.a.b.layout('Lightspeed',136)[1]
    edge={(x+u,y+w)for x,y in ink for u,w in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    check(old[:7*512]==new[:7*512]and old[23*512:]==new[23*512:],'Outside title height')
    for y in range(16):
        at=512*(7+y)
        check(old[at:at+204]==new[at:at+204]and old[at+480:at+512]==new[at+480:at+512],
              'Outside title width')
        for x in range(-2,136):
            off=at+2*(x+104)
            rgb=new[off:off+2]
            check((rgb==c.c.INK)==((x,y)in ink)and ((x,y)not in edge or rgb==c.c.EDGE),'Different title glyph')


def pictures(root,case,export):
    paths=[root/tag/case for tag in ('control','trial')]
    fields=[c.c.log(path,'field.tsv')for path in paths]
    c.c.equal(*fields)
    ticks=range(q.run.FIRST+1,len(run.tape(case)))
    logs=[c.c.log(path,'boss.tsv')for path in paths]
    check(all(len(log)==len(ticks)for log in logs),'Incomplete recording')
    if case not in ('rush','idle'):
        check(c.d.digest(paths[0])==c.d.digest(paths[1]),'Changed alternate input')
        return 0
    check(all(a==b for a,b in zip(*fields)if int(a[0])>=53480),'Different intro')
    streams=[c.c.STREAM(path/'screens.z',114688,ticks)for path in paths]
    for j,t in enumerate(ticks):
        (tick,x),(other,y)=[next(stream)for stream in streams]
        a,b=[log[j]for log in logs]
        check(tick==other==t and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y)and
              a[:3]+a[5:9]+a[10:]==b[:3]+b[5:9]+b[10:],'Different combat frame')
        if t==53113:
            check((a[9],b[9])==('fd2b70','fd2b6c'),'Wrong transfer phase')
        else:
            check(a[9]==b[9],'Changed pointer')
        if 53116<=t<=53149:
            check(x!=y and a[6]=='155b' and a[9:11]==['fd2b6c','0105'],'Unexpected owner')
            paint(x,y)
        else:
            check(x==y,'Unrelated pixels')
        if case=='rush'and t in SHOTS:
            for name,raw in [('control',x),('trial',y)]:
                c.export_picture(root/f'{t}-{name}.png',raw,export)
    return 34


def verify(root=run.ROOT,base=None,trial=None,*,pins=PINS,export=False):
    base=v.verbena.read()if base is None else base
    trial=(root/'test.sfc').read_bytes()if trial is None else trial
    check(v.apply(base)==trial,'Different overlay')
    linked(root,base,trial,pins)
    return dict(control=r.sha(base),trial=r.sha(trial),cold=cold(root),draws=draws(root,base,trial),
                changed={case:pictures(root,case,export)for case in run.CASES})
