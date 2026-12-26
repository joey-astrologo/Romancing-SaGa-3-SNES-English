"""Replay checks for the first Yarmouth backup encounter."""
from hashlib import sha256
from itertools import zip_longest
import json
import os
from . import jasmine_check as c, oleander_cancel as q, oleander_run as run, oleander_draw as draw
from .remaster import check

o,r=q.o,q.r
ROOT=run.ROOT/'aligned'
SHOTS={'rush':(50408,50473,50486,50661,53132,54348),
       'souffle':(50443,50508),'robin':(50574,50754,50934,51114)}
PINS=('3e9c764d948c7ac2145453a6e3b7bc66dac02d8caf3f19b5b16a3e8ad378ca80',
      '54cb57366ba23ad4f47883ab2037b171eafd971b7551297770ccab6ba2ac8633')


def frame(x,y,actor):
    check(actor in ('154c','155b'),'Unexpected actor')
    rows=['fleuret']if actor=='154c'else ['rapier','feint','matador','piercing']
    top,bottom=31,31+16*len(rows)
    check(x[:top*512]==y[:top*512] and x[bottom*512:]==y[bottom*512:],'Changed command height')
    changed=[]
    for index,key in enumerate(rows):
        _,_,_,width,title,*_=o.ROWS[key]
        ink,edge=c.points(title)
        hi=24+16*width
        for half in (0,8):
            start=512*(top+index*16+half)
            if x[start:start+4096]==y[start:start+4096]:
                continue
            changed.append(key)
            for v in range(half,half+8):
                k=512*(top+index*16+v)
                check(x[k:k+60]==y[k:k+60] and x[k+2*hi:k+512]==y[k+2*hi:k+512],'Outside '+title)
                for u in range(32,hi):
                    point=(u-32,v)
                    pix=y[k+u*2:k+u*2+2]
                    check((pix==c.c.INK)==(point in ink)and (point not in edge or pix==c.c.EDGE),
                          f'Changed letter or outline on {title} {point}')
    return changed


def sequence(root,case,export=False):
    folders=[root/tag/case for tag in ('control','trial')]
    tape=run.schedule(case)
    for path in folders:
        check(path.with_suffix('.keys').read_bytes()==tape,'Different replay')
    fields=[c.c.log(p,'field.tsv')for p in folders]
    c.c.equal(*fields)
    ticks=range(run.FIRST+1,len(tape))
    logs=[c.c.log(p,'boss.tsv')for p in folders]
    check(len(fields[0])==len(ticks)+1 and all(len(log)==len(ticks)for log in logs),'Short route')
    visible=0
    for i,((t,x),(u,y))in enumerate(zip_longest(*(c.c.STREAM(p/'screens.z',114688,ticks)for p in folders))):
        a,b=[log[i]for log in logs]
        check(t==u and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y),'Wrong frame')
        check(a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Changed battle')
        if a[9:11]!=b[9:11]:
            check(any(all(0<=int(v[9],16)-0xfd0000-src<=length for v in (a,b))
                      for src,_,_,_,_,_,length,_,_ in o.ROWS.values()),'Unrelated source')
        changed=frame(x,y,a[6])if x!=y else []
        visible+=int(x!=y)
        if t in SHOTS[case]:
            if t in (50408,50508):
                check(changed==['fleuret']*2,'Missing Fleuret')
            if t==50473:
                check(changed==[row for row in list(o.ROWS)[1:]for _ in (0,1)],'Missing Robin command')
            if case=='robin':
                check(changed.count(list(o.ROWS)[SHOTS[case].index(t)+1])==2,'Missed return')
            for tag,raw in [('control',x),('trial',y)]:
                c.export_picture(root/f'{case}-{t}-{tag}.png',raw,export)
    return dict(frames=len(ticks),visible=visible)


def verify(root,base,*,export=False):
    trial=q.apply(base)
    check((root/'test.sfc').read_bytes()==trial,'Wrong trial image')
    for side,image,pin in zip(('control','trial'),(base,trial),PINS):
        digest=r.sha(image)
        full=sha256()
        for key in ('cold',*SHOTS):
            path=root/side/key
            check((path/'sha256.txt').read_text().strip()==digest,'Wrong game recording')
            full.update(bytes.fromhex(c.d.digest(path)))
        check(full.hexdigest()==pin,'Changed ROM evidence')
    cold=[root/key/'cold'for key in ('control','trial')]
    fields=[c.c.log(path,'field.tsv')for path in cold]
    c.c.equal(*fields)
    diff=[i for i,(x,y)in enumerate(zip(*fields))if x!=y]
    check(len(fields[0])==54350 and (len(diff),diff[0],diff[-1])==(1448,50399,52724),'Changed cold timeline')
    for t in (50346,50398,54126,54132,*range(54202,54218)):
        a,b=[(path/f'w{t}.bin').read_bytes()for path in cold]
        check(len(a)==131072 and a==b,'Unexpected RAM at '+str(t))
    for path in cold:
        check(path.with_suffix('.keys').read_bytes()==run.schedule('rush'),'Different cold controls')
        check(c.c.log(path.parent/'rush','field.tsv')==c.c.log(path,'field.tsv')[run.FIRST:],
              'Mismatch between cold and checkpoint')
    data={case:sequence(root,case,export)for case in SHOTS}
    return dict(parent=r.sha(base),trial=r.sha(trial),cold=len(fields[0]),memory_differences=len(diff),groups=data)


def gallery(data,root):
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yarmouth backup · Oleander</title>
<style>{c.d.review.STYLE}h3{{font-size:1rem}}.detail{{position:relative;overflow:hidden;aspect-ratio:170/110}}
.detail img{{position:absolute;top:0;left:0;width:150.588%;margin:0}}</style>
<main><small>ROMANCING SAGA 3 / OLEANDER / PRIVATE BATTLE REVIEW</small>
<h1>Yarmouth’s backup fight</h1>
<p>Souffle and Robin now have English command rows. The game still uses the same weapons, costs and cursor positions. Each pair shows the same frame with identical inputs. Click a picture to inspect the full screen.</p>''']
    def pair(case,tick,title,detail=False):
        html.append(f'<h3>{title} · frame {tick:,}</h3><section>')
        for tag,label in [('control','Before · Japanese commands'),('trial','After · Steam English')]:
            card=c.d.review.pic(root,root/f'{case}-{tick}-{tag}.png',label)
            if detail:
                zoom='<div class="detail">'+card[card.index('<a '):card.index('</figure>')]+'</div>'
                card=card.replace('</figcaption>','</figcaption>'+zoom)
            html.append(card)
        html.append('</section>')
    pair('rush',50408,'Souffle · Fleuret',True)
    pair('rush',50473,'Robin · Rapier, Feint, Matador and Piercing Lightning',True)
    html.append('''<h2>Returning from Defend</h2>
<p>L temporarily shows Defend. B restores the previous command. We checked this second draw separately on every row. The two extra input sequences begin from the same recorded square encounter.</p>''')
    pair('souffle',50508,'Fleuret restored')
    for key,tick in zip(list(o.ROWS)[1:],SHOTS['robin']):
        pair('robin',tick,o.ROWS[key][4]+' restored')
    html.append('''<details><summary>What still appears in Japanese</summary>
<p>The actor headers, Warbat target and attacker, Poison Fangs, and the Lightspeed announcement remain separate. All three examples below are unchanged.</p>''')
    for tick,label in [(50486,'Warbat target'),(50661,'Warbat uses Poison Fangs'),(53132,'Lightspeed')]:
        pair('rush',tick,label)
    notes=os.path.relpath(r.ROOT/'docs/oleander.md',root)
    html.append(f'''</details><h2>Playback checks</h2>
<p>Both runs end in the same defeat. The 54,350-frame power-on pair matches on party, random cursor, event timing and return to the startup screen. In 8,005 paired frames from the checkpoint, only the five command rows changed. There are 50 changed frames on the ordinary route and 852 on the two extra sequences.</p>
<nav><a href="results.json">Measurements</a> · <a href="{notes}">Method and limits</a></nav></main></html>''')
    return ''.join(html)


def publish(root,base):
    data=verify(root,base,export=True)
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text(gallery(data,root))
    return data


def full(root=ROOT):
    from . import primrose,oleander_routes as routes
    base=primrose.read()
    result=verify(root,base)
    image=(root/'test.sfc').read_bytes()
    result['controls']=routes.verify(root/'routes',image)
    result['clocks']=draw.verify(root/'probes',base,image)
    return result
