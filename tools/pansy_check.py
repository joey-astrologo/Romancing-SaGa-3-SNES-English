"""Check battle labels against the cart without the Pansy overlay."""
from collections import Counter
from hashlib import sha256
import json
import os
from . import pansy_run as run
from .remaster import check

p=run.p
r,c=p.r,p.oc.c
SHOTS={'rush':(50362,50408,50422,50473,50486,50661,51670,53132),
       'souffle':(50508,), 'robin':(51114,), 'idle':(54348,62075)}
PINS=('6ef23a79c525fe379b69b2506b6569698e38aa087b15cc590a637bd874e51aa5',
      '2dcfce6f04cddd6ec892f09e0e0bba9921706044a52bed867c14e0b27034a260')
EXPECTED={'rush':(26,24,55,160),'souffle':(158,52,140,37),'robin':(13,690,91,32)}
LABELS=('Souffle','Robin','target','attacker')


def glyph(x,y,who):
    if x[:128*512]==y[:128*512]:
        check(who=='1597','Unexpected lower actor')
        name,dx,dy,hi='attacker',45,135,104
    elif any(
            x[i*512+144:i*512+208]!=y[i*512+144:i*512+208]for i in range(7,23)):
        check(who in ('153d','154c','155b'),'Unexpected target owner')
        name,dx,dy,hi='target',32,7,104
    else:
        check(who in ('154c','155b'),'Unexpected actor')
        name,dx,dy,hi=('Souffle'if who=='154c'else'Robin'),32,7,72
    ink,edge=c.points('Warbat' if name in ('attacker','target') else name)
    check(x[:512*dy]==y[:512*dy] and x[512*(dy+16):]==y[512*(dy+16):],'Outside name height')
    for row in range(16):
        start=512*(dy+row)
        check(x[start:start+62]==y[start:start+62] and
              x[start+hi*2:start+512]==y[start+hi*2:start+512],'Outside name width')
        for col in range(31,hi):
            offset=col-dx,row
            pixel=y[start+col*2:start+col*2+2]
            check((pixel==c.c.INK)==(offset in ink) and
                  (offset not in edge or pixel==c.c.EDGE),f'Unexpected {name} pixel {offset}')
    return name


def sequence(root,case,export=False):
    folders=[root/tag/case for tag in ('control','trial')]
    data=run.schedule(case)
    for path in folders:
        check(path.with_suffix('.keys').read_bytes()==data,'Different controller tape')
    fields=[c.c.log(path,'field.tsv')for path in folders]
    c.c.equal(*fields)
    ticks=range(run.run.FIRST+1,len(data))
    logs=[c.c.log(path,'boss.tsv')for path in folders]
    check(len(fields[0])==len(ticks)+1 and all(len(log)==len(ticks)for log in logs),'Incomplete trial')
    counts=Counter()
    players=set()
    pointers=Counter()
    streams=[c.c.STREAM(path/'screens.z',114688,ticks)for path in folders]
    for index,tick in enumerate(ticks):
        (t,x),(u,y)=[next(s)for s in streams]
        a,b=[log[index]for log in logs]
        check(t==u==tick and a[:4]==[str(t),'256','224',r.sha(x)] and b[3]==r.sha(y),'Changed pixels')
        check(a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Unrelated battle state')
        if a[9:11]!=b[9:11]:
            key=(a[6],*a[9:11],*b[9:11])
            check(key in [('155b','fd14e9','0105','fd14ea','0105'),
                          ('1597','fd0b0b','1105','fd0b0c','1107')],'Unexpected in-flight data')
            pointers[a[6]]+=1
        if x!=y:
            label=glyph(x,y,a[6])
            counts[label]+=1
            if label=='target':
                players.add(a[6])
        if tick in SHOTS[case]:
            for tag,pic in [('control',x),('trial',y)]:
                c.export_picture(root/f'{case}-{tick}-{tag}.png',pic,export)
    check(players=={'153d','154c','155b'},'Missed Warbat owner')
    check(tuple(counts[name]for name in LABELS)==EXPECTED['rush'if case=='idle'else case],
          'Unexpected title count')
    if case=='idle':
        for path in folders:
            for name in ('field.tsv','boss.tsv'):
                old=c.c.log(path.parent/'rush',name)
                check(c.c.log(path,name)[:len(old)]==old,'Different extended route')
        for a,b in zip(*fields):
            if int(a[0])>=54167:
                check(a==b,'Changed intro')
        for tick in (*run.IDLE,len(data)-1):
            a,b=[(where/f'w{tick}.bin').read_bytes()for where in folders]
            check(a==b and len(a)==131072,'Changed intro RAM')
    return dict(frames=len(ticks),labels=dict(counts),mid_transfer=dict(pointers))


def cold(root):
    folders=[root/tag/'cold'for tag in ('control','trial')]
    fields=[c.c.log(path,'field.tsv')for path in folders]
    c.c.equal(*fields)
    for path,log in zip(folders,fields):
        check(path.with_suffix('.keys').read_bytes()==run.schedule('rush'),'Changed power-on tape')
        check(log[run.run.FIRST:]==c.c.log(path.parent/'rush','field.tsv'),'Changed checkpoint route')
    diff=[int(x[0])for x,y in zip(*fields)if x!=y]
    check(len(fields[0])==54350 and diff==list(range(50361,54167)),'Different timeline')
    for tick in set(run.SAMPLES)|set(run.run.k.BATTLE):
        a,b=[(path/f'w{tick}.bin').read_bytes()for path in folders]
        check(len(a)==len(b)==131072,'Short sample')
        if tick==50661:
            mask=p.lower_mask()
            expected=bytearray(a)
            for half in (0,1):
                at=0xa430+512*half
                expected[at:at+160]=mask[half*160:half*160+160]
            a=bytes(expected)
        if 50361<=tick<=54166:
            check(a[:0x1f1b]==b[:0x1f1b] and a[0x1f3c:]==b[0x1f3c:],'Outside stack '+str(tick))
        else:
            check(a==b,'Changed before or after match')
    return len(fields[0])


def digest(root,tag):
    h=sha256()
    for case in ('cold',*run.CASES):
        h.update(bytes.fromhex(c.d.digest(root/tag/case)))
    return h.hexdigest()


def verify(root=run.ROOT,base=None,trial=None,*,pins=PINS,export=False):
    base=p.parent() if base is None else base
    image=p.apply(base)
    trial=(root/'test.sfc').read_bytes()if trial is None else trial
    check(trial==image==(root/'test.sfc').read_bytes(),'Wrong cart')
    for tag,cart,pin in zip(('control','trial'),(base,trial),pins):
        for case in ('cold',*run.CASES):
            check((root/tag/case/'sha256.txt').read_text().strip()==r.sha(cart),'Wrong replay')
        check(digest(root,tag)==pin,'Changed evidence')
    return dict(control=r.sha(base),trial=r.sha(image),cold=cold(root),
                probes=run.draw.verify(root/'probes',base,trial),
                comparisons={name:sequence(root,name,export)for name in run.CASES})


def gallery(root,result):
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yarmouth · Battle names</title>
<style>{c.d.review.STYLE}h3{{font-size:1.02rem}}.zoom{{overflow:hidden;position:relative;aspect-ratio:4.25/1}}
.zoom img{{position:absolute;left:-7%;width:190%;max-width:none;top:-7%;margin:0}}.bottom img{{top:-410%}}</style>
<main><small>ROMANCING SAGA 3 / PANSY / PRIVATE REVIEW</small>
<h1>Yarmouth battle names</h1>
<p>Souffle and Robin take the field against Warbat. Each pair shows the same controller input and frame. Click a picture to see the full screen.</p>''']
    def pair(case,tick,name,zoom=''):
        html.append(f'<h3>{name} · frame {tick:,}</h3><section>')
        for tag,title in [('control','Before · Oleander'),('trial','After · Pansy')]:
            card=c.d.review.pic(root,root/f'{case}-{tick}-{tag}.png',title)
            if zoom:
                detail='<div class="zoom '+zoom+'">'+card[card.index('<a '):card.index('</figure>')]+'</div>'
                card=card.replace('</figcaption>','</figcaption>'+detail)
            html.append(card)
        html.append('</section>')
    pair('rush',50408,'Souffle','top')
    pair('rush',50473,'Robin','top')
    html.append('<h2>Warbat</h2><p>The red target uses the same left edge as the party names. The lower name has 24 pixels of space on each side.</p>')
    pair('rush',50486,'Target selected by Robin','top')
    pair('rush',50661,'Warbat attacks','bottom')
    html.append('<details><summary>Other target owners and returning from Defend</summary>')
    pair('rush',50362,'First actor targeting Warbat')
    pair('rush',50422,'Souffle targeting Warbat')
    pair('souffle',50508,'Fleuret restored')
    pair('robin',51114,'Piercing Lightning restored')
    html.append('''</details><h2>Separate attack windows</h2>
<p>Poison Fangs above, Ultrasonic Wave below and the Lightspeed announcement still use Japanese. These names use separate attack artwork.</p>''')
    pair('rush',51670,'Ultrasonic Wave')
    pair('rush',53132,'Lightspeed')
    html.append('''<details><summary>After defeat</summary><p>The two recordings agree on every RAM digest starting at frame 54,167, including another 9,000 frames through the intro.</p>''')
    pair('idle',54348,'Return to startup')
    pair('idle',62075,'Extended idle')
    notes=os.path.relpath(r.ROOT/'docs/pansy.md',root)
    groups=result['comparisons']
    changed=sum(sum(groups[key]['labels'].values())for key in EXPECTED)
    html.append(f'''</details><h2>Checks</h2><p>Only the names changed in {changed:,} of 8,005 paired battle frames. The two alternate sequences begin at a recorded battle checkpoint. All 29 assisted draw checks are separate from those controller runs.</p>
<nav><a href="results.json">Measurements</a> · <a href="{notes}">Method and limits</a></nav></main></html>''')
    return ''.join(html)


def publish(root=run.ROOT,base=None,trial=None,*,pins=PINS):
    result=verify(root,base,trial,pins=pins,export=True)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'index.html').write_text(gallery(root,result))
    return result
