"""Check the complete Gon journey and every visible speech frame."""
from itertools import zip_longest
import json
from . import haworthia_run as u,verbena_robin_check as v,daphne_check as g
from .remaster import check

h,r,c=u.h,u.r,g.c
PHASES=(154445,156412,161364,162588)
SLOTS=((0x91d,0x91f),(0x962,0x967),(0x96a,0x96d),(0x972,0x975),(0x97e,0x97f),
       (0x982,0x983),(0x9a8,0x9a9),(0x9aa,0x9ac),(0x9ad,0x9ae),(0xa77,0xa91),
       (0x1f37,0x1f67),(0x94e0,0x95c0),(0x96e0,0x97c0),(0xa4f0,0xa5a0),(0xa6f0,0xa7a0))
DRAWS=tuple((t,i)for pair in u.TURNS for i,t in enumerate(pair))
RESIDUAL=((154445,154741),(154745,154779),(156412,156708),(156712,156746),
          (161364,161658),(161950,161984),(162588,162949),(163086,163120))
WINDOWS=((106,236,71),(120,222,135))
GAPS=((40,41),(40,40))


def pair(root,key):
    return [root/s/key for s in u.SIDES]


def digests(root):
    return tuple(r.sha(''.join(c.d.digest(folder)for folder in
                 (root/s/'cold',root/s/'frames',*(root/s/'calls'/k for k in u.CASES))).encode())
                 for s in u.SIDES)


def linked(paths,images,tape):
    for path,img in zip(paths,images):
        g.linked(path,img)
        check(path.with_suffix('.keys').read_bytes()==tape,'Different controller tape')


def journey(root,images,tape,shots):
    paths=pair(root,'cold')
    linked(paths,images,tape)
    for t in (*shots,len(tape)):
        a,b=[(p/f't{t}.png').read_bytes()for p in paths]
        check(a==b,'Changed cold screen '+str(t))
    for t in u.COLD:
        a,b=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
        check(a==b and a[33:37]==b'CPU:'and a[92:96]==b'REG:','Cold CPU drift '+str(t))
    changes=[]
    camp=[]
    files=[(p/'field.tsv').read_bytes().splitlines()for p in paths]
    for t,(a,b) in enumerate(zip_longest(*files)):
        check(a and b and a.startswith(str(t).encode()+b' '),'Absent cold row')
        if a!=b:
            m,n=a.split(),b.split()
            check(len(m)==len(n)==15 and m[:13]+m[14:]==n[:13]+n[14:],'Gameplay change '+str(t))
            changes.append(t)
        if a.split(None,2)[1]==b'852':
            camp.append(t)
    check(camp==list(range(26172,28240))and files[0][camp[0]].split()[5]==b'420000'
          and files[0][camp[-1]].split()[5]==b'420D89','Wrong camp trace')
    check(changes==[t for i,j in RESIDUAL for t in range(i,j+1)]and t+1==len(tape)==u.u.g.END,
          'Unexpected duration of text in working memory')
    for p,lines in zip(paths,files):
        check(lines[153960:165251]==(p.parent/'frames/field.tsv').read_bytes().splitlines(),
              'Detached screen capture')
    return dict(frames=len(tape),residual=len(changes),camp=len(camp),cpu=len(u.COLD))


def speech(raw,i):
    row=h.ROWS[i]
    _,_,_,_,name,_,mark,new,*_=row
    left,right,top=WINDOWS[i]
    points=h.d.points(name,new)
    check((min(x for x,y in points)-left,right-new-1)==GAPS[i]
          and new-max(x for x,y in points if x!=new)==4,'Bad spacing')
    out=bytearray(raw)
    for y in range(16):
        pos=(top+y)*512
        px=pos+mark*2
        check(raw[px:px+2]==(v.old.INK if y in h.d.center.MARK else v.old.PAPER),'Native punctuation')
        for x in range(left,right):
            p=pos+x*2
            check(raw[p:p+2]in (v.old.INK,v.old.PAPER),'Unexpected speech border')
            out[p:p+2]=v.old.INK if (x,y)in points else v.old.PAPER
    return out


def samples(paths,logs):
    phase=[]
    for t in u.SAMPLES:
        a,b=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
        check(all(q[33:37]==b'CPU:'and q[92:96]==b'REG:'for q in (a,b)),'Invalid checkpoint')
        if a!=b:
            phase.append(t)
    check(tuple(phase)==PHASES,'Different transfer phase')
    for t in (*u.SAMPLES,165250):
        data=[(p/f'w{t}.bin').read_bytes()for p in paths]
        for ram,log in zip(data,logs):
            check(len(ram)==131072 and r.sha(ram)==log[t-153960][13],'Detached WRAM')
        check(all(any(a<=n<b for a,b in SLOTS)for n,(x,y)in enumerate(zip(*data))if x!=y),
              'Unexpected WRAM '+str(t))
    return phase


def movie(root,images,tape,export):
    paths=pair(root,'frames')
    linked(paths,images,tape[:165251])
    logs=[c.c.log(p,'field.tsv')for p in paths]
    c.c.equal(*logs)
    actors=[c.c.log(p,'boss.tsv')for p in paths]
    ticks=range(153961,165251)
    check(all(len(rows)==len(ticks)for rows in actors),'Short video')
    phase=samples(paths,logs)
    frames=[c.c.STREAM(p/'screens.z',114688,ticks)for p in paths]
    visible={start+j:(start,i)for start,i in DRAWS for j in range(33-i)}
    graphics={start-4+j for start,i in DRAWS for j in range(37-2*i)}
    for j,t in enumerate(ticks):
        (k,a),(l,b)=[next(stream)for stream in frames]
        m,n=[log[j]for log in actors]
        check(t==k==l and m[:4]==[str(t),'256','224',r.sha(a)]and n[3]==r.sha(b)and
              m[:3]+m[5:9]+m[11:]==n[:3]+n[5:9]+n[11:] and (m[4]!=n[4])==(t in graphics),
              'Video or enemy mismatch '+str(t))
        if t+1 in PHASES:
            check(m[9:11]+n[9:11]==['fd2cee','0910','fd9b25','091e'],'Unexpected live transfer')
        else:
            check(m[9:11]==n[9:11],'Unexpected source change '+str(t))
        if t in visible:
            first,i=visible[t]
            check(m[6]==f'{h.ROWS[i][1]:04x}'and a!=b and b==speech(a,i),'Changed action '+str(t))
            if t==first+12:
                for side,picture in zip(u.SIDES,(a,b)):
                    c.export_picture(root/f'{t}-{side}.png',picture,export)
        else:
            check(a==b,'Unrelated video change '+str(t))
    return dict(frames=len(ticks),visible=len(visible),buffers=len(graphics),turns=len(DRAWS),
                samples=len(u.SAMPLES),active=phase)


DELTA=(14,4,14,4,14,4)+(0,)*12+(724,848,138,604,926,986,830,138,598,908,974)
PINS=('fe053d18007fd48917dc8232c3ef19443a35d099a4649fa062410a70b56a05e7',
      '71912aa548b804ee4a7043fed48d9f9ad057b556ea3ce44f20c873559a5865bb')


def calls(root,images):
    folders=pair(root,'calls')
    for p in folders:
        check((p/'start.mss').read_bytes()==(u.clock.center.CONTROL/'start.mss').read_bytes(),'Other caller fixture')
    shifts={}
    for case,clock in zip(u.CASES,DELTA):
        paths=[p/case for p in folders]
        for p,img in zip(paths,images):
            g.linked(p,img)
        a,b=[c.c.log(p,'speech.tsv')for p in paths]
        m,n=a[-1],b[-1]
        check(a[0]==b[0]and a[0][1]=='C2CC1A'and len(m)==len(n)==13 and m[:10]+m[12:]==n[:10]+n[12:]
              and m[1]==('D9E57C'if case.endswith('bank')else'C2CC3B'),'Different return '+case)
        check(int(n[10])-int(m[10])==clock and int(n[11])-int(m[11])==int(case=='alias'),'Timing '+case)
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Wrong starting graphics')
        exp=bytearray((paths[0]/'after.bin').read_bytes())
        pc=[line[1]for line in b]
        if case in u.ACTIVE:
            i=u.ACTIVE.index(case)%2
            row=h.ROWS[i]
            src,actor,origin,cells=row[:4]
            check(a[0][2:6]==[f'FD{src:04X}',f'{origin:04X}',f'{cells:04X}',f'{actor:04X}']
                  and pc==['C2CC1A','ED61B0','6E5440',('6E5500','6E5560')[i],'C2CC37','C2CC3B'],
                  'Wrong skill '+case)
            length,dest,_=row[-3:]
            pattern=h.d.tiles(row)
            for k in (0,1):
                lo=dest-32768+512*k
                exp[lo:lo+length]=pattern[k*length:k*length+length]
        else:
            check('6E5500'not in pc and '6E5560'not in pc and
                  ('6E5440'in pc)==(case not in u.PREVIOUS),'Unexpected reader '+case)
        check(len(exp)==12288 and exp==(paths[1]/'after.bin').read_bytes(),'Mismatched speech buffer '+case)
        shifts[case]=clock
    check(len(shifts)==len(u.CASES),'Missing cases')
    return shifts


def verify(root,base,trial,tape=None,shots=None,*,pins=PINS,export=False):
    if tape is None:
        tape,shots=u.c.f.cold_inputs()
    check(h.apply(base)==trial==(root/'test.sfc').read_bytes(),'Unrelated combat layer')
    images=r.sha(base),r.sha(trial)
    check(pins==digests(root),'Unrecognized evidence')
    return dict(base=images[0],trial=images[1],controls=r.sha(tape),field=journey(root,images,tape,shots),
                battle=movie(root,images,tape,export),calls=calls(root,images))


def gallery(root):
    review=c.d.review
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Id Break and Aim</title><style>{review.STYLE}
.zoom{{overflow:hidden;position:relative;aspect-ratio:4.5/1}}
.zoom img{{width:180%;position:absolute;max-width:none;margin:0}}</style><main>
<small>HAWORTHIA / PRIVATE COMBAT REVIEW</small>
<h1>Id Break and Aim</h1>
<p>These eight calls come from one controller journey through the Archfiend Palace. Each pair shows the same video frame. Select a picture to inspect the full scene.</p>
<p>Id Break has 40 pixels of space on the left and 41 on the right. Aim has 40 on either side. Both leave three clear pixels before the exclamation mark.</p>''']
    for idx,(first,i)in enumerate(DRAWS):
        if not i:
            page.append('<h2>'+('First encounter','Second encounter','Final encounter · turn one','Final encounter · turn two')[idx//2]+'</h2>')
        tick=first+12
        actor='Bow user' if not i else 'Charl'
        page.append(f'<h3>{actor} · {h.ROWS[i][4]} · frame {tick:,}</h3><section>')
        for side,caption in zip(u.SIDES,('Before','After')):
            card=review.pic(root,root/f'{tick}-{side}.png',f'{caption} · {h.ROWS[i][4]}')
            anchor=card[card.index('<a '):card.index('</figure>')]
            dy=round(-(WINDOWS[i][2]-6)*180*4.5/256,2)
            zoom='<div class="zoom">'+anchor.replace('<img ',f'<img style="left:-70%;top:{dy}%" ')+'</div>'
            page.append(card.replace('</figcaption>','</figcaption>'+zoom))
        page.append('</section>')
    return ''.join(page)+'</main></html>\n'


def publish(root,base,trial,tape=None,shots=None,*,pins=PINS):
    result=verify(root,base,trial,tape,shots,pins=pins,export=True)
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
