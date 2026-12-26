"""The two independently verified Yarmouth battle changes, shown in order."""
from filecmp import cmp
import json
import os
from . import verbena_speed_check as s, verbena_robin_check as b
from .remaster import check

v,w=s.v,b.w


def continuity(speed,robin):
    for key in ('cold',*s.run.CASES):
        old=speed/'trial'/key
        new=robin/'control'/key
        for name in ('field.tsv','sha256.txt')+(() if key=='cold' else ('boss.tsv','screens.z')):
            check(cmp(old/name,new/name,shallow=False),'Unlinked title and speech recordings')


def gallery(root,speed,robin):
    continuity(speed,robin)
    review=s.c.d.review
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Robin’s turn in Yarmouth</title>
<style>{review.STYLE}
h3{{font-size:1.08rem}}.crop{{overflow:hidden;position:relative;aspect-ratio:5/1}}
.crop img{{width:142%;position:absolute;left:-37%;max-width:none;top:-389%;margin:0}}
.top img{{top:0}}summary{{cursor:pointer}}</style><main>
<small>ROMANCING SAGA 3 / PRIVATE BATTLE REVIEW</small>
<h1>Robin’s turn in Yarmouth</h1>
<p>Thomas’s party faces Warbat. Both columns show the same frame from controller replays. Select a picture to see the original resolution.</p>
<h2>Lightspeed appears above the fight</h2>
<p>Robin’s upper action title has no exclamation point in Japanese. The English title keeps that convention. Mikhail’s separate spoken “Lightspeed!” still has its punctuation.</p>''']
    def pair(path,stem,label,top=False):
        html.append(f'<h3>{label}</h3><section>')
        for tag,name in [('control','Before'),('trial','After')]:
            card=review.pic(root,path/f'{stem}-{tag}.png',name+' · '+label)
            crop=card[card.index('<a '):card.index('</figure>')]
            card=card.replace('</figcaption>',f'</figcaption><div class="crop{" top" if top else ""}">{crop}</div>')
            html.append(card)
        html.append('</section>')
    pair(speed,53132,'Lightspeed · 41 px each side · frame 53,132',True)
    html.append('''<p>The title stays visible for 34 frames. Its panel, Robin’s name, the enemy and the background stay in place.</p>
<h2>Three spoken moves</h2>
<p>Choosing other commands changes which move Robin calls out. Each bubble lasts 32 frames. All three use Steam’s names and three clear pixels before the original exclamation mark.</p>''')
    casts=[(key,start,i)for key,rows in b.CASTS.items()for start,i in rows]
    def bubble(key,start,i):
        pair(robin,f'{key}-{start+10}',f'{w.ROWS[i][4]}! · {b.GAPS[i][0]} px each side · frame {start+10:,}')
    for n in range(3):
        case=next(row for row in casts if row[2]==n)
        bubble(*case)
        casts.remove(case)
    html.append('<details><summary>Ten more casts from the same controller routes</summary>')
    for row in casts:
        bubble(*row)
    notes=os.path.relpath(v.r.ROOT/'docs/verbena-speed.md',root)
    html.append(f'''</details><h2>What matched</h2>
<p>Each layer passed a 54,350-frame power-on replay and seven checkpoint continuations. The pictures changed only inside the intended titles and bubbles. The party, random cursor and battle outcomes matched on each paired tape.</p>
<p>Separate assisted probes checked the caller and timing. Seven rejected speech requests returned one scanline later in the same frame. The six previously translated speech calls kept their exact clocks.</p>
<nav><a href="results.json">Measurements</a> · <a href="{notes}">Method and limits</a></nav></main></html>''')
    return ''.join(html)


def publish(root=v.ROOT,speed=s.run.ROOT,robin=w.FINAL,base=None,title=None,trial=None,
            *,title_pins=s.PINS,robin_pins=b.PINS):
    if title is None:
        title=(speed/'test.sfc').read_bytes()
    result=dict(title=s.verify(speed,base,title,pins=title_pins,export=True),
                speech=b.verify(robin,title,trial,pins=robin_pins,export=True))
    html=gallery(root,speed,robin)
    root.mkdir(parents=True,exist_ok=True)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'index.html').write_text(html)
    return result
