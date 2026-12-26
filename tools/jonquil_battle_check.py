"""Bounded graphics proof for Thomas's alternative Yarmouth controller routes."""
from collections import deque
import json
import os
from . import jonquil_battle as v, redbud_wave_draw as wave
from .remaster import check

s,r=v.s,v.r
c=s.c
PINS=('670a935940c42c705c85fd24d13206dab6aea7badded6d423e0c66d16feb2884',
      '9d4046f5fc73436df55c43905a459d1a73eeff38f3bbb217f3f21dad6cba5fd6')
CLOCKS={'up':(0,2,0,0,738,440,1082,880,970,692,440,1122,908,1004,694,326,404,486,582,
              740,400,432,526,616,0,0,0,0,0,820,814,0,88,0,168,0),
        'low':(0,16,0,390,308,0,522,584,306,222,156,460,516,390,348,0,522,590,0,0,0)}
LINES={'up':{6,9,11,12,13,14,16,17,18,19,22,23},'low':{4,11,12,13,16,17}}
MASKS={'up':((0x8430,128),(0x8430,96),(0x8430,176),(0x8430,176)),
       'low':((0xb470,160),(0xa440,96),(0xa680,160))}
# Inclusive frame intervals, half-open screen columns, first text scanline.
ROWS=((52231,52264,'Tumble','153d',182,240,7,11,11),
      (52387,52420,'Poison Strike','1597',30,104,7,2,2),
      (52389,52420,'Soilfish','1597',36,80,135,3,3),
      (53077,53108,'Warbat','1597',64,150,143,25,25),
      (53400,53433,'Poison Fangs','15a6',30,104,7,2,3),
      (53403,53433,'Warbat','15a6',50,136,199,25,25),
      (54065,54098,'Kick','153d',198,240,7,10,10),
      (54255,54286,'Warbat','1597',64,150,143,25,25))
SHOTS=(52244,52400,53090,53412,54079,54264)
TRANSFER={52228:('fd2dca','0105','fd2dc4','0105'),52383:('fd0b13','1107','fd0b13','1109'),
          52384:('fd3303','0105','fd3300','0105'),53071:('fd0b0c','120b','fd0b08','120b'),
          53396:('fd0b0c','1909','fd0b0c','190b'),53397:('fd32f9','0105','fd32f6','0105'),
          54249:('fd0b0c','120b','fd0b08','120b')}
PHASES=(52229,52384,52385,53072,53397,53398,54250)


def masks():
    return {'up':(v.q.a.pack('Tumble',56,(11,11)),v.q.a.pack('Kick',40,(10,10)),v.w.tiles(0),v.strike()),
            'low':(v.fill('Warbat',56,80,50,136),v.fill('Soilfish',32,48,36,80),v.fill('Warbat',64,80,64,150))}


def assisted(root,base,trial):
    out={}
    for group in ('up','low'):
        upper=group=='up'
        inputs=v.fixtures(upper)
        logs=[]
        folders=[root/tag/group for tag in ('control','trial')]
        call,end=('C2CC78','C2CC7C')if upper else('C2C9E2','C2C9E6')
        for folder,cart in zip(folders,(base,trial)):
            check((folder/'start.mss').read_bytes()==(wave.q.k.center.CONTROL/'start.mss').read_bytes()
                  and (folder/'draw/sha256.txt').read_text().strip()==r.sha(cart)
                  and (folder/'cases.tsv').read_text()==''.join(' '.join(f'{i:X}'for i in row)+'\n'for row in inputs),
                  'Different assisted fixtures')
            logs.append(c.c.log(folder/'draw','draw.tsv'))
            check(len(logs[-1])==len(CLOCKS[group])*2==len(inputs)*2,'Missing transfer')
        tiles=masks()[group]
        for i,(_,ptr,bank,actor,origin,width,event,length)in enumerate(inputs):
            (a,x),(b,y)=[log[2*i:2*i+2]for log in logs]
            check(a==b and a[:2]==[str(i+1),call]and a[3:6]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}']
                  and a[7:9]==[f'{actor:04X}',f'{length:02X}']and a[17]==f'{event:04X}'
                  and (not width or int(a[6],16)==width),'Changed input arguments')
            check(x[1]==end and x[:14]+x[16:]==y[:14]+y[16:] and int(y[14])-int(x[14])==CLOCKS[group][i]
                  and int(y[15])-int(x[15])==int(i in LINES[group]),'Unexpected return')
            for pc in (call,end):
                old,new=[(p/'draw'/f'{i+1}-{pc}.bin').read_bytes()for p in folders]
                if pc==end and i<len(tiles):
                    buf=bytearray(old)
                    start,n=MASKS[group][i]
                    for j in (0,1):
                        off=start-0x8200+512*j
                        buf[off:off+n]=tiles[i][j*n:(j+1)*n]
                    if upper and i>=2:
                        buf[0x80:0xe0]=v.w.birch.TOP[-96:]
                        buf[0x680:0x6e0]=v.w.birch.BOTTOM[-96:]
                    old=buf
                check(len(old)==14336 and old==new,f'Wrong buffer {group} {i+1} {pc}')
        out[group]=dict(cases=len(inputs),active=len(tiles),clocks=list(CLOCKS[group]),line_shifts=sorted(LINES[group]))
    return out


def label(raw,row):
    _,_,text,_,left,right,top,a,b=row
    ink,edge=v.w.p.oc.c.points(text)
    dx=left+a-min(x for x,y in ink)
    check(right-1-dx-max(x for x,y in ink)==b,'Wrong title margin')
    for y in range(16):
        line=(top+y)*512
        for x in range(left,right):
            pix=raw[line+x*2:line+x*2+2]
            check((pix==c.c.INK)==((x-dx,y)in ink)and(pix==c.c.EDGE)==((x-dx,y)in edge),'Stroke mismatch')


def wider(old,new,earlier):
    for y in range(3,27):
        a=y*512
        b=a+220
        check(old[b-80:b]==earlier[b-80:b],'Occupied extension')
        line=new[a+60:b]
        if 7<=y<=22:
            check(line[-12:]==c.c.EDGE+c.c.INK*4+c.c.EDGE,'Changed right edge')
        else:
            level=min(y-3,26-y)
            expected=(c.c.EDGE*76+old[b-8:b],c.c.INK*76+c.c.EDGE*2+old[b-4:b],
                      c.c.INK*78+c.c.EDGE+old[b-2:b],c.c.EDGE*74+c.c.INK*5+c.c.EDGE)[level]
            check(line==expected,'Incorrect extended frame')


def sequence(root,key,export):
    folders=[root/tag/key for tag in ('control','trial')]
    traces=[c.c.log(p,'field.tsv') for p in folders]
    c.c.equal(*traces)
    logs=[c.c.log(p,'boss.tsv')for p in folders]
    ticks=range(s.q.run.FIRST+1,len(s.run.tape(key)))
    check(all(len(log)==len(ticks)for log in logs),'Incomplete movie')
    movies=[c.c.STREAM(p/'screens.z',114688,ticks)for p in folders]
    older=deque(maxlen=40)
    changed=0
    for n,t in enumerate(ticks):
        (i,x),(j,y)=[next(movie)for movie in movies]
        a,b=[log[n]for log in logs]
        check(t==i==j and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y) and
              a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Frame drift')
        here=key==('matador' if t<53000 else 'pierce')
        if here and t in TRANSFER:
            check(tuple(a[9:11]+b[9:11])==TRANSFER[t],'Unexpected transfer')
        else:
            check(a[9:11]==b[9:11],'Unexpected source')
        active=[row for row in ROWS if here and row[0]<=t<=row[1]]
        if active:
            check(x!=y,'Missing panel')
            changed+=1
            expected=bytearray(x)
            for row in active:
                check(a[6]==row[3],'Unexpected owner')
                label(y,row)
                _,_,_,_,left,right,top,_,_=row
                if left==30:
                    wider(x,y,older[0])
                    right,y1,y2=110,3,27
                else:
                    y1,y2=top,top+16
                for pos in range(y1,y2):
                    lo,hi=pos*512+left*2,pos*512+right*2
                    expected[lo:hi]=y[lo:hi]
            check(expected==y,'Outside panel')
        else:
            check(x==y,'Unexpected changed frame')
        if here and t in SHOTS:
            for tag,data in [('control',x),('trial',y)]:
                c.export_picture(root/f'{t}-{tag}.png',data,export)
        older.append(x)
    return dict(changed=changed,frames=len(ticks),ram=sum(x!=y for x,y in zip(*traces)))


def phases(root):
    slots=((0x91d,0x91e),(0x962,0x975),(0x97e,0x97f),(0x9a8,0x9b0),(0x9fa,0x9fd),(0xa77,0xa97),
           (0x1f2d,0x1f68),(0x8280,0x82e0),(0x8430,0x84e0),(0x8630,0x86e0),(0x8880,0x88e0),
           (0xa440,0xa4a0),(0xa640,0xa720),(0xa880,0xa920),(0xb470,0xb510),(0xb670,0xb710))
    count=0
    for key,ticks in v.TICKS.items():
        paths=[root/tag for tag in ('control','trial')]
        for p in paths:
            check(c.c.log(p/key,'field.tsv')==c.c.log(p/'cpu'/key,'field.tsv'),'Detached phase sample')
        for t in ticks:
            x,y=[(p/'cpu'/key/f's{t}.bin').read_bytes()[:119]for p in paths]
            check(x[33:37]==y[33:37]==b'CPU:'and x[92:96]==y[92:96]==b'REG:'and(x!=y)==(t in PHASES),
                  'Changed CPU phase '+str(t))
            a,b=[(p/key/f'w{t}.bin').read_bytes()for p in paths]
            check(len(a)==len(b)==131072 and all(any(lo<=i<hi for lo,hi in slots)
                  for i,(x,y)in enumerate(zip(a,b))if x!=y),'Unexpected RAM difference')
            count+=1
    return dict(samples=count,transfer_differences=list(PHASES))


def verify(root=v.FINAL,base=None,trial=None,*,pins=PINS,export=False):
    base=v.j.read()if base is None else base
    trial=(root/'test.sfc').read_bytes()if trial is None else trial
    check(v.apply(base)==trial,'Unexpected battle layer')
    s.linked(root,base,trial,pins,cpu=v.TICKS)
    for name in ('cold','rush','robin','souffle','idle','feint'):
        check(c.d.digest(root/'control'/name)==c.d.digest(root/'trial'/name),'Changed '+name)
    return dict(control=r.sha(base),trial=r.sha(trial),probes=assisted(root,base,trial),cpu=phases(root),
                tapes={k:sequence(root,k,export)for k in v.TICKS})


def gallery(root):
    review=c.d.review
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Two more Yarmouth encounters</title>
<style>{review.STYLE}
h3{{font-size:1.08rem}}.zoom{{overflow:hidden;position:relative;aspect-ratio:4.5/1}}
.zoom img{{width:160%;position:absolute;max-width:none;margin:0}}summary{{cursor:pointer}}</style><main>
<small>YARMOUTH / PRIVATE CONTROLLER REVIEW</small><h1>Two more Yarmouth encounters</h1>
<p>Thomas’s alternate battle choices reveal Soilfish and two Warbats. Six moves and names appear in seven new panel positions. Each pair comes from the same replay frame. Select a picture for its original size.</p>''']
    def pair(t,heading,rects):
        page.append(f'<h3>{heading} · frame {t:,}</h3><section>')
        for side,title in [('control','Before'),('trial','After')]:
            card=review.pic(root,root/f'{t}-{side}.png',title+' · '+heading)
            inner=card[card.index('<a '):card.index('</figure>')]
            strips=''
            for x,y in rects:
                # Full width is 160 console pixels, height 35.6.
                left=round(-x/160*100,2)
                top=round(-y/160*4.5*100,2)
                strike=inner.replace('<img ',f'<img style="left:{left}%;top:{top}%" ')
                strips+='<div class="zoom">'+strike+'</div>'
            page.append(card.replace('</figcaption>','</figcaption>'+strips))
        page.append('</section>')
    page.append('<h2>Soilfish encounter</h2>')
    pair(52244,'Tumble · 11 px each side',[(96,0)])
    pair(52400,'Poison Strike · 2 px each side, Soilfish · 3 px',[(0,0),(0,125)])
    page.append('''<p>Both two-cell poison titles extend 40 pixels into the sky and masonry. Across all 68 frames, the new strip covers the same background pixels that were visible before the action. The lower names keep the original window size.</p>
<h2>Two Warbats</h2>''')
    pair(53090,'First Warbat · 25 px each side',[(26,133)])
    pair(53412,'Poison Fangs · 2 px left, 3 right, second Warbat · 25 px',[(0,0),(12,189)])
    pair(54079,'Kick · 10 px each side',[(96,0)])
    pair(54264,'First Warbat uses Ultrasonic Wave · lower name only',[(26,133)])
    notes=os.path.relpath(r.ROOT/'docs/jonquil-battle.md',root)
    page.append(f'''<h2>What stayed the same</h2>
<p>All 200 changed frames are confined to the pictured panels. Party, random cursor and outcomes match on both controller tapes. The ordinary 54,350-frame replay and five other continuations remain identical.</p>
<p>Seven of 78 CPU samples differ during the new graphics transfers. The following samples match again. The separate assisted checks measure seven matches and fifty other requests.</p>
<nav><a href="results.json">Measurements</a> · <a href="{notes}">Method and limits</a></nav></main></html>''')
    return ''.join(page)


def publish(root=v.FINAL,base=None,trial=None,*,pins=PINS):
    result=verify(root,base,trial,pins=pins,export=True)
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
