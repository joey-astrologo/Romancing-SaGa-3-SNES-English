"""Replay checks for the strict two-move trial, also reused by Sundew."""
from filecmp import cmp
from hashlib import sha256
from . import marigold_robin as v, marigold_trial as rejected, verbena_robin_check as b
from .remaster import check
r,s=b.r,b.title
PINS=('0b92676efdf67b587160f890c702c2ad0e749e34e0a467ac1f7f23fe789ed793',
      '057c692155d292cbada90fe222375821c73ddaaebae9f2cac533eaf8d70dc028')
PRIOR={'second':('01ea0796211f605940fc87171d750ce738ff15973f582dbd3c066163e7d415aa',66745,863,5),
       'before':('0cda8cafbf3548ea35e9042c84882b0169a5ed9f8610f2062b5aae0e69708e0c',67654,356,0),
       'after':('5313a9f87bef66514b6c5cd111161a7160f35c30703f497d52f3edf2e50c234d',68794,460,0)}
TIMES=(12,0,2,0,0,0,0,0,0,0,704,860,942,0,348,0,0,0,0,0,790,922,994,0,422)
LINES={'feintbank','screwactor','screworigin','screwwidth','screwbank'}


def palace(root,trial,parent=v.m.FINAL,base_sha=v.m.SHA):
    report={}
    for key in v.n.CASES:
        pair=[parent/'routes/narcissus'/key,root/'palace'/key]
        for path,digest in zip(pair,(base_sha,r.sha(trial))):
            check((path/'sha256.txt').read_text().strip()==digest and
                  path.with_suffix('.keys').read_bytes()==v.n.tape(key,45),'Detached palace input')
        a,c=map(b.c.d.digest,pair)
        check(a==c,'Changed palace observations '+key)
        report[key]=c
    return report


def negative():
    result={}
    for case,(digest,tick,count,other) in PRIOR.items():
        ref=v.m.FINAL/'routes/narcissus'/case
        for path,sha in ((rejected.FINAL/'routes/narcissus'/case,rejected.SHA),
                         (v.previous.v.ROOT/'earlier'/case,v.previous.SHA)):
            check((path/'sha256.txt').read_text().strip()==sha and b.c.d.digest(path)==digest
                  and cmp(ref/'screens.z',path/'screens.z',shallow=False),'Changed negative control')
            for name,index,num in (('field.tsv',13,count),('boss.tsv',4,other)):
                a,c=[b.c.c.log(p,name)for p in (ref,path)]
                diffs=[int(x[0])for x,y in zip(a,c)if x!=y]
                check(len(a)==len(c) and all(x[:index]+x[index+1:]==y[:index]+y[index+1:]for x,y in zip(a,c))
                      and len(diffs)==num and (not diffs or diffs[0]==tick-(name=='boss.tsv')),'Wrong rejected shift')
        result[case]=dict(first_field=tick,field=count,boss=other)
    return result


def fixture_digest(root,side,extra):
    h=sha256()
    for group,names in [('draws',v.previous.probe.CASES),('extra',extra)]:
        for name in names:
            h.update(bytes.fromhex(b.c.d.digest(root/side/group/name)))
    return h.hexdigest()


def probes(root,base,trial,times,lines,extra,active):
    check(len(times)==len(v.previous.probe.CASES),'Probe count changed')
    result={}
    for group,cases in [('draws',v.previous.probe.CASES),('extra',extra)]:
        for index,case in enumerate(cases):
            paths=[root/tag/group/case for tag in ('control','trial')]
            for p,cart in zip(paths,(base,trial)):
                check((p/'sha256.txt').read_text().strip()==r.sha(cart)and
                      cmp(p.parent/'start.mss',v.previous.probe.prior.k.center.CONTROL/'start.mss',shallow=False),
                      'Detached probe '+case)
            a,c=[b.c.c.log(path,'speech.tsv')for path in paths]
            check(a[0]==c[0]and a[0][1]=='C2CC1A' and
                  cmp(paths[0]/'before.bin',paths[1]/'before.bin',shallow=False),'Different argument state')
            x,y=a[-1],c[-1]
            delta=int(y[10])-int(x[10])
            scan=int(y[11])-int(x[11])
            stop='D9E57C'if group=='extra'else'D9E546'
            check(x[1]==(stop if case.endswith('bank')else'C2CC3B')and
                  x[:10]+x[12:]==y[:10]+y[12:]and delta==(0 if group=='extra'else times[index])
                  and scan==int(case in lines),'Changed probe time or return '+case)
            before,after=[(p/'after.bin').read_bytes()for p in paths]
            if case in active:
                ptr,actor,origin,width=v.previous.ROWS[index][:4]
                check(c[0][2:6]==[f'FD{ptr:04X}',f'{origin:04X}',f'{width:04X}',f'{actor:04X}'] and
                      [r[1]for r in c[-6:]]==['6DB210','5EF9C0','6DB290',f'{0x6db300+64*index:06X}',
                                               'C2CC37','C2CC3B'],'Missing mark service')
                before=b.expected(before,index,0x8000)
            else:
                check(all(row[1]!='6DB290' for row in c),'Unexpected activation')
                if case in v.previous.probe.PRIOR:
                    check(a==c,'Different earlier speech route')
                if group=='extra':
                    for pc in ('5EF900','C2CC1E','C2CC37','D9E57C'):
                        if pc=='5EF900'and case=='old':
                            continue
                        check([row for row in a if row[1]==pc]==[row for row in c if row[1]==pc],
                              'Changed prior call '+case+' '+pc)
            check(len(before)==12288 and before==after,'Unexpected tile transfer '+case)
            result[case]=[delta,scan]
    return result


def strict_frames(root):
    # Two straight Piercing Lightning calls remain Japanese here. Screwdriver
    # appears twice in the second half of the same input tape.
    paths=[root/tag/'pierce'for tag in ('control','trial')]
    fields=[b.c.c.log(p,'field.tsv')for p in paths]
    b.c.c.equal(*fields)
    ticks=range(s.q.run.FIRST+1,len(s.run.tape('pierce')))
    logs=[b.c.c.log(p,'boss.tsv')for p in paths]
    check(all(len(log)==len(ticks)for log in logs),'Short strict movie')
    streams=[b.c.c.STREAM(p/'screens.z',114688,ticks)for p in paths]
    starts=(52669,53809)
    for j,t in enumerate(ticks):
        (i,x),(k,y)=[next(stream)for stream in streams]
        a,c=[log[j]for log in logs]
        check(t==i==k and a[:4]==[str(t),'256','224',r.sha(x)]and c[3]==r.sha(y)and
              a[:3]+a[5:9]+a[11:]==c[:3]+c[5:9]+c[11:],'Different strict state')
        if t+5 in starts:
            check(a[9:11]==['fd2bb0','130d']and c[9:11]==['fd9b25','1321'],'Wrong draw phase')
        else:
            check(a[9:11]==c[9:11],'Wrong title pointer')
        if any(start<=t<start+32 for start in starts):
            check(a[6]=='155b' and x!=y and y==b.paint(x,2),'Wrong strict Screwdriver')
        else:
            check(x==y,'Changed strict video')


def verify(root=v.FINAL):
    base=v.m.read()
    trial=v.apply(base)
    check(r.sha(trial)==v.SHA,'Different two-move trial')
    s.linked(root,base,trial,PINS,cpu=v.previous.SAMPLES)
    for name in ('cold','rush','idle','souffle','matador','robin'):
        check(b.c.d.digest(root/'control'/name)==b.c.d.digest(root/'trial'/name),'Changed '+name)
    strict_frames(root)
    return dict(trial=v.SHA,control=v.m.SHA,feint=b.sequence(root,'feint',False),
                screw=64,palace=palace(root,trial),negative=negative(),
                probes=probes(root,base,trial,TIMES,LINES,v.EXTRA,('feint','screw')))
