"""Verify width, borders and the complete Warbat combat replay."""
from collections import Counter,deque
import os
import json
from . import redbud_wave_run as run
from .remaster import check

q,w,r=run.p,run.w,run.r
c=q.p.oc.c
PINS=('f405da97639cddfed68adea4a3d0446085a53e4e8fb5322d0e35b21375edc15a',
      'eb312bbbe1dbe553039f16348c917f4a722a0348625aa861576660e8279b77e4')
SHOTS={'rush':(50408,50661,51670,52370,52900,53132,53670),'souffle':(50851,),'robin':(51631,),'idle':(62075,)}
WINDOWS={'rush':((50644,0),(51649,1),(52357,0),(52888,0),(53656,1)),
         'souffle':((50835,1),(51879,0)),'robin':((51621,0),)}
SCRATCH={50643:('15c3','30b3'),51648:('0fb2','e6ae'),52356:('83ad','efb3'),
         52887:('9aad','fcb3'),53655:('9bb1','44ae')}
SAMPLES={0:(50643,50645,50661,52356,52370,52887,52900),1:(51648,51650,51670,53655,53670)}


def picture(before,after,earlier,i):
    width=w.ROWS[i][5]
    stop=38+width
    ink=w.layout(i)
    edge={(x+u,y+v)for x,y in ink for u,v in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    check(before[:3*512]==after[:3*512]and before[27*512:]==after[27*512:],'Beyond upper panel')
    for row in range(3,27):
        a=512*row
        b=a+2*stop
        check(before[a:a+60]==after[a:a+60]and before[b:a+512]==after[b:a+512],'Outside title')
        check(before[b-80:b]==earlier[b-80:b],'Occupied or moving background in extension')
        line=after[a+60:b]
        if 7<=row<=22:
            check(line[-12:]==c.c.EDGE+c.c.INK*4+c.c.EDGE,'Changed right edge')
            for x in range(-2,width):
                col=2*(x+2)
                pix=line[col:col+2]
                check((pix==c.c.INK)==((x,row-7)in ink) and (pix==c.c.EDGE)==((x,row-7)in edge),
                      'Unexpected stroke or outline')
        else:
            level=min(row-3,26-row)
            if level==0:
                expected=c.c.EDGE*(width+4)+before[b-8:b]
            elif level==1:
                expected=c.c.INK*(width+4)+c.c.EDGE*2+before[b-4:b]
            elif level==2:
                expected=c.c.INK*(width+6)+c.c.EDGE+before[b-2:b]
            else:
                expected=c.c.EDGE*(width+2)+c.c.INK*5+c.c.EDGE
            check(line==expected,'Wrong rounded corner or horizontal edge')


def sequence(root,case,export=False):
    folders=[root/tag/case for tag in ('control','trial')]
    data=q.schedule(case)
    for path in folders:
        check(path.with_suffix('.keys').read_bytes()==data,'Different controller input')
    fields=[c.c.log(path,'field.tsv')for path in folders]
    c.c.equal(*fields)
    ticks=range(q.run.FIRST+1,len(data))
    logs=[c.c.log(path,'boss.tsv')for path in folders]
    check(len(fields[0])==len(ticks)+1 and all(len(log)==len(ticks)for log in logs),'Short run')
    targets=WINDOWS['rush'if case=='idle'else case]
    expected={tick:i for first,i in targets for tick in range(first,first+34)if tick<len(data)}
    mid={first-3:i for first,i in targets}
    streams=[c.c.STREAM(path/'screens.z',114688,ticks)for path in folders]
    history=deque(maxlen=40)
    for index,tick in enumerate(ticks):
        (t,x),(u,y)=[next(s)for s in streams]
        a,b=[log[index]for log in logs]
        check(t==u==tick and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y),'Changed pixels')
        check(a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Battle state changed')
        if tick in mid:
            source=('fd32f9','fd379d')[mid[tick]]
            check(a[6]=='1597' and a[9:11]==[source,'0105']and
                  b[9:11]==[('fd32f9','fd379f')[mid[tick]],'0107'],'Unexpected transfer')
        else:
            check(a[9:11]==b[9:11],'Changed pointer outside transfer')
        if tick in expected:
            i=expected[tick]
            check(x!=y and a[6]=='1597' and a[9]==f'fd{w.ROWS[i][0]:04x}','Changed actor or title')
            picture(x,y,history[0],i)
        else:
            check(x==y,'Unrelated visual change')
        history.append(x)
        if tick in SHOTS[case]:
            for tag,pic in [('control',x),('trial',y)]:
                c.export_picture(root/f'{case}-{tick}-{tag}.png',pic,export)
    if case=='idle':
        for path in folders:
            for name in ('field.tsv','boss.tsv'):
                old=c.c.log(path.parent/'rush',name)
                check(c.c.log(path,name)[:len(old)]==old,'Different route')
        check(all(x==y for x,y in zip(*fields)if int(x[0])>=54167),'Changed startup RAM')
        for tick in (*q.IDLE,len(data)-1):
            a,b=[(where/f'w{tick}.bin').read_bytes()for where in folders]
            check(a==b and len(a)==131072,'Intro mismatch')
    counts=Counter(expected.values())
    return dict(frames=len(ticks),visible={row[3]:counts[i]for i,row in enumerate(w.ROWS)})


def cold(root):
    folders=[root/tag/'cold'for tag in ('control','trial')]
    fields=[c.c.log(path,'field.tsv')for path in folders]
    c.c.equal(*fields)
    for path,log in zip(folders,fields):
        check(path.with_suffix('.keys').read_bytes()==q.schedule('rush'),'Changed cold tape')
        check(log[q.run.FIRST:]==c.c.log(path.parent/'rush','field.tsv'),'Different resumed route')
    diff=[int(x[0])for x,y in zip(*fields)if x!=y]
    check(len(fields[0])==54350 and (len(diff),diff[0],diff[-1])==(1951,50642,54166),'Changed timeline')
    check((folders[0]/'s50240.bin').read_bytes()==(folders[1]/'s50240.bin').read_bytes(),'Different battle start')
    for tick in run.TICKS:
        a,b=[(path/f's{tick}.bin').read_bytes()[:119]for path in folders]
        check(a==b and a.startswith(b'#!s9xsnp') and a[33:37]==b'CPU:'and a[92:96]==b'REG:','CPU phase')
    for tick in set(run.SAMPLES)|set(q.run.k.BATTLE)|set(run.TICKS):
        a,b=[(path/f'w{tick}.bin').read_bytes()for path in folders]
        check(len(a)==len(b)==131072,'Short sample')
        for i,samples in SAMPLES.items():
            if tick in samples:
                a=w.probe.expected(a,i,0)
        if tick in SCRATCH:
            check((a[0x9fa:0x9fc].hex(),b[0x9fa:0x9fc].hex())==SCRATCH[tick],'Changed interrupt scratch')
            a=a[:0x9fa]+b[0x9fa:0x9fc]+a[0x9fc:]
        if 50642<=tick<=54166:
            end=0x1f58 if tick in SCRATCH else 0x1f41
            check(a[:0x1f2e]==b[:0x1f2e] and a[end:]==b[end:],'Unexpected RAM '+str(tick))
        else:
            check(a==b,'Changed outside encounter')
    return dict(frames=len(fields[0]),digest_changes=len(diff),cpu_samples=len(run.TICKS))


def verify(root=run.ROOT,control=None,trial=None,*,pins=PINS,export=False):
    from . import pansy_check as old
    control=w.base.read()if control is None else control
    trial=(root/'test.sfc').read_bytes()if trial is None else trial
    check(w.apply(control)==trial==(root/'test.sfc').read_bytes()and len(pins)==2,'Wrong trial')
    for tag,cart,pin in zip(('control','trial'),(control,trial),pins):
        for case in ('cold',*q.CASES):
            check((root/tag/case/'sha256.txt').read_text().strip()==r.sha(cart),'Wrong capture')
        check(old.digest(root,tag)==pin,'Changed replay data')
    return dict(control=r.sha(control),trial=r.sha(trial),cold=cold(root),
                draws=w.probe.verify(root/'probes',control,trial),
                runs={case:sequence(root,case,export)for case in q.CASES})


def gallery(root):
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Warbat attacks in Yarmouth</title>
<style>{c.d.review.STYLE}
h3{{font-size:1.06rem}}.zoom{{overflow:hidden;position:relative;aspect-ratio:4.25/1}}
.zoom img{{position:absolute;left:-7%;width:185%;max-width:none;top:-5%;margin:0}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE BATTLE REVIEW</small>
<h1>Warbat attacks in Yarmouth</h1>
<p>Both titles use Steam’s wording. The left edge stays put and the right edge moves 40 pixels. The enlarged strip shows the upper panel. Click either picture to see the full frame.</p>''']
    def pair(case,tick,label,detail=False):
        html.append(f'<h3>{label} · frame {tick:,}</h3><section>')
        for tag,name in [('control','Before · Redbud'),('trial','After · wider title')]:
            card=c.d.review.pic(root,root/f'{case}-{tick}-{tag}.png',name)
            if detail:
                zoom='<div class="zoom">'+card[card.index('<a '):card.index('</figure>')]+'</div>'
                card=card.replace('</figcaption>','</figcaption>'+zoom)
            html.append(card)
        html.append('</section>')
    pair('rush',50661,'Poison Fangs · 2 pixels left, 3 right',True)
    pair('rush',51670,'Ultrasonic Wave · 3 pixels on both sides',True)
    html.append('''<h2>What the wider titles cover</h2>
<p>In all 245 changed frames, the extra width covers the same stonework or sky visible 40 frames earlier. Warbat, the party and the lower label stay visible. The timing of all five ordinary attacks matches the original.</p>
<details><summary>Other turns and alternate controls</summary>''')
    for t in (52370,52900,53670):
        pair('rush',t,'Ultrasonic Wave'if t==53670 else'Poison Fangs')
    pair('souffle',50851,'Ultrasonic Wave after Souffle returns from Defend')
    pair('robin',51631,'Poison Fangs after Robin returns from Defend')
    html.append('''</details><details><summary>Unchanged commands, Lightspeed and startup</summary>
<p>Lightspeed still has its separate Japanese speech bubble. The command list and return to the opening sequence are unchanged.</p>''')
    pair('rush',50408,'Souffle')
    pair('rush',53132,'Lightspeed')
    pair('idle',62075,'Extended idle')
    notes=os.path.relpath(r.ROOT/'docs/redbud-wave.md',root)
    html.append(f'''</details><h2>Playback checks</h2><p>The two power-on runs match on party, random cursor, attacks and defeat. All 16 CPU samples agree. RAM hashes agree again from frame 54,167 through the extended intro.</p>
<nav><a href="results.json">Measurements</a> · <a href="{notes}">Method and limits</a></nav></main></html>''')
    return ''.join(html)


def publish(root=run.ROOT,control=None,trial=None,*,pins=PINS):
    result=verify(root,control,trial,pins=pins,export=True)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'index.html').write_text(gallery(root))
    return result
