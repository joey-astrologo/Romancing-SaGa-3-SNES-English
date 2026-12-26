"""Verify the optional speech layer at the three live Robin command choices."""
import json
import os
from . import verbena_speed_check as title, verbena_robin as w, orchid_check as old
from .remaster import check

c,r=title.c,title.r
PINS=('0b92676efdf67b587160f890c702c2ad0e749e34e0a467ac1f7f23fe789ed793',
      '8dbd220693b7f89519039b3920750bb4c8b77c5d8924f6c2866b922519710404')
DRAW_TIMES=(12,-8,2,0,0,0,0,0,0,846,550,700,782,484,188,846,1036,1114,774,496,590,768,828,512,262)
LINES={'piercewidth','piercebank','screwactor','screworigin','screwwidth','screwmap','screwbank'}
CASTS={'robin':((51203,1),(52087,1)),
       'feint':tuple((t,0)for t in (50546,51338,51818,52262,52943,53382,53654)),
       'pierce':((50605,1),(51613,1),(52669,2),(53809,2))}
GAPS=((36,36),(23,23),(46,46))
TRANSFERS=(('fd2b63','1312','131c'),('fd2b94','130e','1320'),('fd2bb0','130d','1321'))


def expected(data,i,offset=0):
    want=bytearray(data)
    n,dest,src=w.ROWS[i][-3:]
    mask=w.tiles(i)
    for half in (0,1):
        pos=dest-offset+512*half
        want[pos:pos+n]=mask[half*n:(half+1)*n]
    return bytes(want)


def draws(root,control,trial):
    report={}
    for case,cycles in zip(w.probe.CASES,DRAW_TIMES):
        paths=[root/tag/'draws'/case for tag in ('control','trial')]
        for d,image in zip(paths,(control,trial)):
            check((d/'sha256.txt').read_text().strip()==r.sha(image)and
                  (d.parent/'start.mss').read_bytes()==(w.probe.prior.k.center.CONTROL/'start.mss').read_bytes(),
                  'Changed assisted image')
        a,b=[c.c.log(path,'speech.tsv')for path in paths]
        check(a[:2]==b[:2]and [x[1]for x in a[:2]]==['C2CC1A','5EF900'],'Unexpected speech caller')
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Different staging input')
        x,y=a[-1],b[-1]
        check(x[:10]+x[12:]==y[:10]+y[12:]and int(y[10])-int(x[10])==cycles and
              int(y[11])-int(x[11])==int(case in LINES),'Wrong return '+case)
        check(x[1]==('D9E546' if case.endswith('bank')else'C2CC3B'),'Missing return')
        before,after=[(path/'after.bin').read_bytes()for path in paths]
        if case in w.probe.ACTIVE:
            i=w.probe.ACTIVE.index(case)
            ptr,actor,origin,width=w.ROWS[i][:4]
            check(a[0][2:6]==[f'FD{ptr:04X}',f'{origin:04X}',f'{width:04X}',f'{actor:04X}']and
                  [x[1]for x in b]==['C2CC1A','5EF900','5EDEA0','6DB210','5EF9C0','6DB290',
                                     f'{0x6db300+64*i:06X}','C2CC37','C2CC3B'],'Wrong activation')
            before=expected(before,i,0x8000)
        elif case in w.probe.PRIOR:
            check(a==b,'Changed previous speech clocks')
        else:
            check(any(x[1]=='6DB210'for x in b)and all(x[1]!='6DB290'for x in b),'Guard did not reject')
        check(len(before)==12288 and before==after,'Incorrect speech transfer')
        report[case]=[cycles,int(case in LINES)]
    check(len(report)==len(w.probe.CASES),'Incomplete speech controls')
    return report


def paint(raw,i):
    _,_,_,_,name,_,native,mark,*_=w.ROWS[i]
    left,right=w.PAPER[i]
    pts=w.o.d.points(name,mark)
    check(mark-max(x for x,y in pts if x!=mark)==4 and
          (min(x for x,y in pts)-left,right-mark-1)==GAPS[i],'Changed spacing')
    result=bytearray(raw)
    for y in range(16):
        start=(151+y)*512
        check(raw[start+2*native:start+2*native+2]==(old.INK if y in w.o.d.center.MARK else old.PAPER),
              'Missing Japanese punctuation')
        for x in range(left,right):
            index=start+2*x
            check(raw[index:index+2]in (old.PAPER,old.INK),'Obscured label')
            result[index:index+2]=old.INK if (x,y)in pts else old.PAPER
    return result


def sequence(root,key,export):
    folders=[root/tag/key for tag in ('control','trial')]
    fields=[c.c.log(path,'field.tsv')for path in folders]
    c.c.equal(*fields)
    route=title.run.tape(key)
    ticks=range(title.q.run.FIRST+1,len(route))
    logs=[c.c.log(path,'boss.tsv')for path in folders]
    check(all(len(x)==len(ticks)for x in logs),'Incomplete replay')
    sources={t-(6 if i==1 else 5):i for t,i in CASTS[key]}
    visible={start+j:i for start,i in CASTS[key]for j in range(32)}
    streams=[c.c.STREAM(p/'screens.z',114688,ticks)for p in folders]
    for j,t in enumerate(ticks):
        (tick,x),(other,y)=[next(stream)for stream in streams]
        a,b=[log[j]for log in logs]
        check(tick==other==t and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y)and
              a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Different battle frame')
        if t in sources:
            ptr,oldpos,newpos=TRANSFERS[sources[t]]
            check(a[6]=='155b' and a[9:11]==[ptr,oldpos]and b[9:11]==['fd9b25',newpos],'Unexpected source')
        else:
            check(a[9:11]==b[9:11],'Different unrelated draw')
        if t in visible:
            check(a[6]=='155b' and x!=y and y==paint(x,visible[t]),'Unexpected bubble at '+str(t))
            if t-10 in (start for start,i in CASTS[key]):
                for label,raw in zip(('control','trial'),(x,y)):
                    c.export_picture(root/f'{key}-{t}-{label}.png',raw,export)
        else:
            check(x==y,'Unrelated pixels')
    return dict(frames=len(ticks),visible=len(visible),ram=sum(x!=y for x,y in zip(*fields)))


def phases(root,control,trial):
    count=0
    for key,ticks in w.SAMPLES.items():
        paths=[root/tag/'cpu'/key for tag in ('control','trial')]
        for path in paths:
            check(c.c.log(path,'field.tsv')==c.c.log(path.parent.parent/key,'field.tsv'),'Detached CPU probe')
        for t in ticks:
            a,b=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
            check(a==b and a[33:37]==b'CPU:' and a[92:96]==b'REG:','CPU phase shifted')
            x,y=[(root/tag/key/f'w{t}.bin').read_bytes()for tag in ('control','trial')]
            if 50546<=t<50578:
                x=expected(x,0)
            elif 50604<=t<50637:
                x=expected(x,1)
            elif 52669<=t<52701:
                x=expected(x,2)
            check(len(x)==len(y)==131072 and x[:0x1f2f]==y[:0x1f2f]and x[0x1f41:]==y[0x1f41:],
                  'Unrelated RAM '+str(t))
            count+=1
    return count


def verify(root=w.FINAL,control=None,trial=None,*,pins=PINS,export=False):
    control=w.v.apply(w.v.verbena.read()) if control is None else control
    trial=(root/'test.sfc').read_bytes() if trial is None else trial
    check(w.apply(control)==trial,'Unexpected speech edits')
    title.linked(root,control,trial,pins,cpu=w.SAMPLES)
    for key in ('cold','rush','idle','souffle','matador'):
        check(c.d.digest(root/'control'/key)==c.d.digest(root/'trial'/key),'Changed '+key)
    return dict(control=r.sha(control),trial=r.sha(trial),cpu=phases(root,control,trial),
                cases={k:sequence(root,k,export)for k in CASTS},probes=draws(root,control,trial))
