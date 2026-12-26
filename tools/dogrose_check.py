"""Check only the observed text windows on Sarah's forest and snow route."""
from itertools import zip_longest
import json
from . import dogrose_run as u
from .remaster import check

d,r=u.d,u.r
j=d.b.j
c=j.c
MOVIES=(*u.MOVIES,('end',207500,208050))
PHASES=(59817,59818,61512,81106,207625)
TRANSFER={59816:('fd0f01','120b','fd0f02','120d'),59817:('fd3851','0105','fd3850','0105'),
          61511:('fd0f02','120b','fd0f02','120d'),81105:('fd0f02','120b','fd0f02','120d')}
# Inclusive frames and half-open coordinates within native 256 by 224 frames.
ROWS=tuple((n,n+23,'Wrapper',f'{d.OWNERS[i%5]:04x}',30,96,7,3,21)for i,n in enumerate(u.TARGETS))+(
    (59820,59853,'Acid','1597',30,64,7,6,6),(59822,59853,'Wrapper','1597',64,136,143,15,15),
    (61516,61547,'Wrapper','1597',64,136,143,15,15),(81112,81143,'Wrapper','1597',64,136,143,15,15),
    (207627,207660,'Acid','15a6',30,64,7,6,6),(207630,207660,'Wrapper','15a6',50,122,199,15,15))
SHOTS=(59836,61534,81125,207633,56604,56694,56784,56874,56964)
SLOT_RANGES=((0x91d,0x91e),(0x962,0x975),(0x97e,0x97f),(0x9a8,0x9b0),(0x9fa,0x9fd),
             (0xa77,0xa97),(0x1f28,0x1f68),(0x8430,0x84c0),(0x8630,0x86c0),
             (0xa690,0xa710),(0xa890,0xa910),(0xb470,0xb4f0),(0xb670,0xb6f0))


def compare_memory(paths,t):
    x,y=[(d/f'w{t}.bin').read_bytes()for d in paths]
    check(len(x)==len(y)==131072 and all(any(a<=k<b for a,b in SLOT_RANGES)
          for k,(i,jj)in enumerate(zip(x,y))if i!=jj),'Unexpected WRAM at '+str(t))
    return r.sha(x),r.sha(y)


def movie(root,key,lo,end,images,export):
    folders=[root/s/key for s in u.SIDES]
    for folder,img in zip(folders,images):
        check((folder/'sha256.txt').read_text().strip()==r.sha(img)and
              folder.with_suffix('.keys').read_bytes()==u.sr.approach()[:end],'Wrong clip or controls')
    logs=[c.c.log(path,'boss.tsv')for path in folders]
    records=[c.c.log(path,'field.tsv')for path in folders]
    c.c.equal(*records)
    ticks=range(lo+1,end)
    check(all(len(g)==len(ticks)for g in logs)and all(len(g)==len(ticks)+1 for g in records),'Short clip')
    frames=[c.c.STREAM(path/'screens.z',114688,ticks)for path in folders]
    snapshots=tuple(t for t in u.SAMPLE if lo<t<end)if key!='end'else (*range(207620,207630),207640,207675,207745,208000)
    for t in snapshots:
        x,y=[(p/f's{t}.bin').read_bytes()[:119]for p in folders]
        check(x[33:37]==y[33:37]==b'CPU:'and x[92:96]==y[92:96]==b'REG:'and (x!=y)==(t in PHASES),
              'Changed CPU sample '+str(t))
        check(compare_memory(folders,t)==tuple(row[t-lo][13]for row in records),'Detached snapshot')
    changed=0
    for k,t in enumerate(ticks):
        (i,x),(ii,y)=[next(frame)for frame in frames]
        a,z=[log[k]for log in logs]
        check(t==i==ii and a[:4]==[str(t),'256','224',r.sha(x)]and z[3]==r.sha(y)and
              a[:3]+a[5:9]+a[11:]==z[:3]+z[5:9]+z[11:],'Video or actor mismatch '+str(t))
        if t in TRANSFER:
            check(tuple(a[9:11]+z[9:11])==TRANSFER[t],'Different live draw')
        else:
            check(a[9:11]==z[9:11],'Different coordinates')
        matches=[row for row in ROWS if row[0]<=t<=row[1]]
        if not matches:
            check(x==y,'Unexpected screen delta '+str(t))
            continue
        changed+=1
        expect=bytearray(x)
        check(x!=y,'No visible translation')
        for row in matches:
            _,_,text,owner,left,right,top,l,rgt=row
            check(a[6]==owner,'Wrong panel owner')
            j.label(y,row)
            for scan in range(top,top+16):
                start,stop=512*scan+2*left,512*scan+2*right
                expect[start:stop]=y[start:stop]
        check(y==expect,'Changed outside panel '+str(t))
        if t in SHOTS:
            for side,raw in zip(u.SIDES,(x,y)):
                c.export_picture(root/f'{t}-{side}.png',raw,export)
    return dict(frames=len(ticks),visible=changed,cpu=len(snapshots))


def route(root,images):
    paths=[root/'walk'/s for s in u.SIDES]
    tape=u.sr.approach()+u.sr.s.moves('w50')
    for p,img in zip(paths,images):
        check((p/'sha256.txt').read_text().strip()==r.sha(img)and p.with_suffix('.keys').read_bytes()==tape,
              'Wrong cold replay')
    for t in (56000,63000,80000,207500,214505,214674):
        left,right=[(p/f's{t}.bin').read_bytes()for p in paths]
        check(left[:119]==right[:119]and left[33:37]==b'CPU:' and left[92:96]==b'REG:',
              'Changed cold CPU state '+str(t))
    for t in (*u.sr.SHOTS,len(tape)):
        a,z=[(p/f't{t}.png').read_bytes()for p in paths]
        check(a==z,'Changed walk picture '+str(t))
    for t in {*u.sr.SHOTS,56000,63000,80000,207500,214505,214674,len(tape)-1}:
        compare_memory(paths,t)
    changes=[]
    for t,(x,y)in enumerate(zip_longest(*[(p/'field.tsv').read_bytes().splitlines()for p in paths])):
        check(x and y and int(x.split(maxsplit=1)[0])==t,'Missing field sample')
        if x!=y:
            a,z=x.split(),y.split()
            check(a[:13]+a[14:]==z[:13]+z[14:] and len(a)==len(z)==15,'Gameplay change '+str(t))
            changes.append(t)
    check(t+1==len(tape)==214724,'Truncated walk')
    for key,lo,end in MOVIES:
        for s,p in zip(u.SIDES,paths):
            clip=(root/s/key/'field.tsv').read_bytes()
            check((p/'field.tsv').read_bytes().splitlines()[lo:end]==clip.splitlines(),'Detached '+key)
    spans=[(t,t+23)for t in u.TARGETS]
    spans.extend(((59817,60741),(61512,61809),(81106,81144),(207625,208257)))
    expected=[i for first,last in sorted(spans)for i in range(first,last+1)]
    check(changes==expected,'Unexpected duration of residual text')
    return dict(frames=len(tape),changes=len(changes),first=changes[0],last=changes[-1])


CLOCKS={'up':(6,6,288,382,454,548,638,288,382,454,548,638)+(0,)*12,
        'names':(6,8,24,24,24,24,24,198,202,0,330,398,274,202,0,440,496,366,0,0,36,98)+(0,)*16}
LINES={'up':{2,4,5,6,7,9,10,11},'names':{7,10,11,13}}
PORTS={0:('C2CC78','C2CC7C'),2:('C244DB','C244DF'),3:('C2C9E2','C2C9E6')}


def expected(old,row):
    if row not in d.ACTIVE:
        return old
    if row[0]==0:
        start,pattern=0x8430,d.acid()
    elif row[0]==2:
        start,pattern=0x8430,d.p.s.cedar.tiles('Wrapper',4)
    elif row[4]==0x120b:
        start,pattern=0xa690,d.v.fill('Wrapper',72,64,64,136)
    else:
        start,pattern=0xb470,d.v.fill('Wrapper',56,64,50,122)
    result=bytearray(old)
    n=len(pattern)//2
    for k in (0,1):
        a=start-0x8200+512*k
        result[a:a+n]=pattern[k*n:(k+1)*n]
    return result


def assisted(root,images):
    summary={}
    for group in CLOCKS:
        inputs=u.cases(group=='up')
        paths=[root/s/group/'draw' for s in u.SIDES]
        logs=[]
        for path,img in zip(paths,images):
            check((path/'sha256.txt').read_text().strip()==r.sha(img)and
                  (path.parent/'start.mss').read_bytes()==(d.v.w.probe.q.k.center.CONTROL/'start.mss').read_bytes()and
                  (path.parent/'cases.tsv').read_text()==''.join(' '.join(f'{x:X}'for x in row)+'\n'for row in inputs),
                  'Unrelated Mesen fixtures')
            logs.append(c.c.log(path,'draw.tsv'))
            check(len(logs[-1])==2*len(CLOCKS[group])==2*len(inputs),'Short transfer log')
        for i,row in enumerate(inputs):
            kind,ptr,bank,actor,origin,width,event,length=row
            (a,x),(b,y)=[log[i*2:i*2+2]for log in logs]
            call,end=PORTS[kind]
            check(a==b and a[:2]==[str(i+1),call]and a[3:6]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}']and
                  a[7:9]==[f'{actor:04X}',f'{length:02X}']and a[17]==f'{event:04X}'and
                  (not width or int(a[6],16)==width)and(row not in d.ACTIVE[:2]or a[6]=='0002'),
                  f'Different request {group} {i+1}')
            check(x[:2]==[str(i+1),end]and len(x)==len(y)==19 and x[:14]+x[16:]==y[:14]+y[16:]and
                  int(y[14])-int(x[14])==CLOCKS[group][i]and int(y[15])-int(x[15])==int(i in LINES[group]),
                  f'Unexpected return {group} {i+1}')
            for pc in (call,end):
                old,new=[(path/f'{i+1}-{pc}.bin').read_bytes()for path in paths]
                check(len(old)==14336 and (expected(old,row)if pc==end else old)==new,
                      f'Different transfer {group} {i+1} {pc}')
        summary[group]=dict(cases=len(inputs),matches=sum(row in d.ACTIVE for row in inputs),
                            clocks=list(CLOCKS[group]),next_line=[i+1 for i in sorted(LINES[group])])
    return summary


def digests(root):
    def folders(side):
        return [root/'walk'/side,*(root/side/k for k,_,_ in MOVIES),
                *(root/side/k/'draw' for k in CLOCKS)]
    return tuple(r.sha(''.join(c.d.digest(path)for path in folders(s)).encode())for s in u.SIDES)


PINS=('8d1983081bc4477f3c9dc8964e68f68d3b0f683a064f13ff0d3fdf9123027676',
      'f9a7376f3441e6f1bdf1d122818a62ac9735a4e4442204a1fd9c311b4b12474e')


def verify(root,base,trial,*,pins=PINS,export=False):
    check(d.apply(base)==trial==(root/'test.sfc').read_bytes(),'Unrelated translation')
    inputs=base,trial
    check(pins==digests(root),'Unrecognized evidence')
    return dict(control=r.sha(base),trial=r.sha(trial),walk=route(root,inputs),
                movies={k:movie(root,k,lo,end,inputs,export)for k,lo,end in MOVIES},
                assisted=assisted(root,inputs))


def gallery(root):
    review=c.d.review
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sarah faces Wrapper</title><style>{review.STYLE}
.zoom{{overflow:hidden;position:relative;aspect-ratio:4.5/1}}
.zoom img{{width:160%;position:absolute;max-width:none;margin:0}}</style><main>
<small>DOGROSE / PRIVATE BATTLE REVIEW</small>
<h1>Sarah faces Wrapper</h1>
<p>The same controller inputs select Wrapper four times across five party positions. The forest and snow formations also reveal Acid above the fight and the enemy name below it. All images come from the paired replay at the stated frame.</p>''']
    def pair(t,caption,positions):
        page.append(f'<h3>{caption} · frame {t:,}</h3><section>')
        for side,title in zip(u.SIDES,('Before','After')):
            card=review.pic(root,root/f'{t}-{side}.png',title+' · '+caption)
            anchor=card[card.index('<a '):card.index('</figure>')]
            crops=''
            for y in positions:
                top=round(-y/160*4.5*100,2)
                crops+='<div class="zoom">'+anchor.replace('<img ',f'<img style="left:0;top:{top}%" ')+'</div>'
            page.append(card.replace('</figcaption>','</figcaption>'+crops))
        page.append('</section>')
    pair(SHOTS[0],'Forest · Acid and Wrapper',(0,133))
    pair(SHOTS[3],'Snow · Acid and Wrapper',(0,188))
    page.append('<p>Acid has 6 pixels of clear space on each side. Wrapper has 15 on each side. These enemy panels have no speech punctuation. The window edges stay in place.</p><h2>Two more attacks</h2>')
    for t in SHOTS[1:3]:
        pair(t,'Forest · Wrapper',(133,))
    page.append('<h2>Choosing a target</h2><p>The red cursor label keeps the existing left alignment with a 3-pixel inset. There are 21 pixels after the name.</p>')
    for i,t in enumerate(SHOTS[4:]):
        pair(t,f'Party position {i+1} · Wrapper',(0,))
    return ''.join(page)+'</main></html>\n'


def publish(root,base,trial,*,pins=PINS):
    result=verify(root,base,trial,pins=pins,export=True)
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def previous(root,base,trial):
    """A stricter comparison for older commands, including all WRAM hashes."""
    check(r.sha(base)==d.PARENT and r.sha(trial)==d.SHA,'Expected the isolated pair')
    checks={}
    def same(name,old,new):
        for path,cart in ((old,base),(new,trial)):
            check((path/'sha256.txt').read_text().strip()==r.sha(cart),'Wrong '+name)
        check(c.d.digest(old)==c.d.digest(new),'Changed artifacts in '+name)
        if old.with_suffix('.keys').is_file():
            check(old.with_suffix('.keys').read_bytes()==new.with_suffix('.keys').read_bytes(),
                  'Different controller tape '+name)
        with (old/'field.tsv').open() as fp:
            checks[name]=sum(1 for _ in fp)
    for case in ('route','fight','khalid'):
        same(case,d.a.FINAL/'routes'/case,root/'palace'/case)
    for case in ('cold','rush','matador','pierce'):
        same(case,root/'yarmouth/control'/case,root/'yarmouth/trial'/case)
    return checks
