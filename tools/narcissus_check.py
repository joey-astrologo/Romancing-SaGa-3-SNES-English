"""Five paired inputs, fifteen positions, two full routes and exact transfer checks."""
from hashlib import sha256
from itertools import zip_longest
import json
from . import narcissus_draw as draw, narcissus_run as run, jasmine_check as c
from .remaster import check

n,r=run.n,run.n.r
ROOT=run.ROOT
META=n.j.p.f.META
PINS=('e70382799226d8d15c5b556a93779779df1f641dfff6a561391370b87989f339',
      '35891e18c639ed58e1372b5eb9919d7949bd3ff47eea26ce5b34aebfe188fd8c')


CLOCKS={
    'thirda':[18,0],'thirdb':[54,0],'thirdc':[-2,0],'seconda':[18,0],'secondb':[-32,0],
    'secondc':[-2,0],'secondd':[18,0],'shorta':[-30,0],'shortb':[54,0],'shortc':[-50,0],
    'beforea':[-30,0],'beforeb':[-2,0],'aftera':[-30,0],'afterb':[4,0],'afterc':[-2,0],
    'owner':[866,1],'bank':[232,0],'width':[680,1],'origin':[1042,1],'event':[80,0],
    'size':[780,1],'alias':[294,0],
}


def frame(x,y,rows):
    top=31
    bottom=top+16*len(rows)
    check(x[:512*top]==y[:512*top]and x[512*bottom:]==y[512*bottom:],'Changed command height')
    touched=[]
    for row,i in enumerate(rows):
        _,_,_,width,title,*_=META[i]
        ink,edge=c.points(title)
        hi=24+16*width
        for half in (0,8):
            start=512*(top+row*16+half)
            if x[start:start+4096]==y[start:start+4096]:
                continue
            touched.append(row)
            for v in range(half,half+8):
                k=512*(top+row*16+v)
                check(x[k:k+60]==y[k:k+60] and x[k+2*hi:k+512]==y[k+2*hi:k+512],'Outside '+title)
                for u in range(32,hi):
                    point=(u-32,v)
                    pix=y[k+u*2:k+u*2+2]
                    check((pix==c.c.INK)==(point in ink)and (point not in edge or pix==c.c.EDGE),
                          f'Changed letter or outline on {title} {point}')
    return touched


def compare(root,case,export=False,*,control=n.PARENT,candidate=n.SHA):
    hero,t0,rows=run.CASES[case]
    dirs=[root/case/k for k in ('control','trial')]
    tape=run.tape(case,45)
    for folder,digest in zip(dirs,(control,candidate)):
        check((folder/'sha256.txt').read_text().strip()==digest and
              folder.with_suffix('.keys').read_bytes()==tape,'Changed recording')
    fields=[c.c.log(p,'field.tsv')for p in dirs]
    c.c.equal(*fields)
    ticks=range(run.j.START[hero]+1,len(tape))
    logs=[c.c.log(p,'boss.tsv')for p in dirs]
    check(len(fields[0])==len(ticks)+1 and all(len(log)==len(ticks) for log in logs),'Short route')
    shots={t0+102+180*i:i for i in range(len(rows))}
    visible=0
    for i,((t,x),(u,y))in enumerate(zip_longest(*(c.c.STREAM(p/'screens.z',114688,ticks)for p in dirs))):
        a,b=[log[i]for log in logs]
        check(t==u and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y),'Wrong video')
        check(a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Changed combat')
        if a[9:11]!=b[9:11]:
            if a[9]!=b[9]:
                check((case,t,a[9],b[9])==('third',23607,'fe9dbe','fe9dba') and a[10]==b[10]and x==y,
                      'Unexpected native cursor')
            else:
                check(any(0<=int(a[9],16)-0xfd0000-META[row][0]<=META[row][6] and
                          int(a[10],16)==META[row][2]==int(b[10],16)-2 for row in rows),
                      'Changed command origin')
        changed=frame(x,y,rows)if x!=y else []
        visible+=int(x!=y)
        if t in shots:
            check(changed==[j for j in range(shots[t]+1)for _ in range(2)],'Missed return')
            for tag,raw in [('control',x),('trial',y)]:
                c.export_picture(root/f'{case}-{t}-{tag}.png',raw,export)
    return dict(frames=len(ticks),visible=visible,shots=list(shots))


def verify(root=ROOT,base=None,*,export=False):
    parent=n.parent()if base is None else base
    image=n.apply(parent)
    control,candidate=r.sha(parent),r.sha(image)
    check(image==(root/'test.sfc').read_bytes(),'Changed cartridge')
    for key in ('route','fight','khalid'):
        check((root/key/'sha256.txt').read_text().strip()==candidate and c.d.digest(root/key)==c.d.PINS[key][1],
              'Changed ordinary route '+key)
    for hero,digest in [('katarina','5164e185fea1462dfb114cdca63950bb68e230865762b5c80f27944fe6a3a105'),
                        ('khalid','967f521cfb177b645b25c8d57fc376ed135a6a4654ef7940a78f15b0e7680ec8')]:
        path=root/'jasmine'/hero
        check((path/'sha256.txt').read_text().strip()==candidate and path.with_suffix('.keys').read_bytes()==run.j.script(hero,'restore')
              and c.d.digest(path)==digest==c.d.digest(c.ROOT/'buttons'/hero/'restore/trial'),
              'Changed Jasmine cancellation')
    for side,pin in zip(('control','trial'),PINS):
        total=sha256()
        for key in run.CASES:
            total.update(bytes.fromhex(c.d.digest(root/key/side)))
        check(total.hexdigest()==pin,'Unexpected capture data')
    clocks=draw.verify(root/'draw',control,candidate)
    check(clocks==CLOCKS,'Changed clocks')
    groups={key:compare(root,key,export,control=control,candidate=candidate)for key in run.CASES}
    return dict(parent=control,trial=candidate,clocks=clocks,groups=groups,
                frames=sum(y['frames']for y in groups.values()),visible=sum(y['visible']for y in groups.values()))


def gallery(data,root=ROOT):
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Narcissus · Returning from Defend</title>
<style>{c.d.review.STYLE}</style><main><small>ROMANCING SAGA 3 / NARCISSUS / PRIVATE STUDY</small>
<h1>Returning from Defend</h1>
<p>Press L to show Defend and B to return. Each comparison shows the same battle after returning.
The old reader restored one Japanese line each time. On the right the selected command keeps
its Steam name. The rows above it have already gone through this same sequence.</p>
<aside>These Snes9x captures use controller input from recorded opening checkpoints. Both sides
continue selecting actions for another 1,800 frames. Click any picture to inspect the original pixels.</aside>''']
    headings={'third':'Mikhail acts third on Katarina’s route','second':'Mikhail acts second on Khalid’s route',
              'short':'Katarina with Masquerade on Khalid’s route','before':'Before learning Blunt Strike',
              'after':'After learning Blunt Strike'}
    for key,group in data['groups'].items():
        html.append(f'<h2>{headings[key]}</h2>')
        for i,t in zip(run.CASES[key][-1],group['shots']):
            html.append(f'<h3>{META[i][4]} · frame {t:,}</h3><section>')
            for side,text in [('control','Jasmine · before'),('trial','Narcissus · after')]:
                html.append(c.d.review.pic(root,root/f'{key}-{t}-{side}.png',text))
            html.append('</section>')
    html.append(f'''<h2>Coverage</h2><p>The five comparisons cover {data["frames"]:,} paired frames.
Only the restored rows differ on {data["visible"]:,} visible frames. Party, random cursor, costs,
action timing and results match. Separate Mesen calls verify complete mask bytes and rejected inputs.</p>
<nav><a href="results.json">Return clocks and frames</a> · <a href="../../../docs/narcissus.md">Method and limitations</a></nav></main></html>''')
    return ''.join(html)


def publish(root=ROOT,base=None):
    data=verify(root,base,export=True)
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text(gallery(data,root))
    return data
