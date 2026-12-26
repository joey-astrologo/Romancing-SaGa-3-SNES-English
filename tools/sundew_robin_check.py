"""Verify the three spoken moves, their callers and the held palace regression."""
from filecmp import cmp
import json
import os
from . import sundew_robin as v, marigold_robin_check as c
from .remaster import check

s,b,r=c.s,c.b,c.r
PINS=('0b92676efdf67b587160f890c702c2ad0e749e34e0a467ac1f7f23fe789ed793',
      '8336c267f292e101af58219efc0529cf49eed42f29492c65001e84e4f4575609')
TIMES=(12,-8,2,0,0,0,0,0,0,738,704,860,942,0,348,738,928,1006,0,388,790,922,994,0,422)
LINES=c.LINES|{'piercewidth'}


def positions(root=v.ROOT/'phases',base=None,trial=None,*,palace=v.FINAL/'palace'):
    base=v.u.read()if base is None else base
    trial=v.apply(base)if trial is None else trial
    check(v.apply(base)==trial,'Different phase image')
    rows=0
    for name,ticks in v.PHASES.items():
        paths=[root/tag/name for tag in ('control','trial')]
        for folder,cart in zip(paths,(base,trial)):
            check((folder/'sha256.txt').read_text().strip()==r.sha(cart)
                  and folder.with_suffix('.keys').read_bytes()==v.m.n.tape(name,45),
                  'Changed phase capture')
            for element in ('boss.tsv','field.tsv','screens.z'):
                check(cmp(folder/element,palace/name/element,shallow=False),'Different palace route')
        for t in ticks:
            a,d=[(path/f's{t}.bin').read_bytes()[:119]for path in paths]
            check(a==d and a[33:37]==b'CPU:'and a[92:96]==b'REG:','Changed CPU phase')
            x,y=[(path/f'w{t}.bin').read_bytes()for path in paths]
            check(len(y)==131072 and x==y,'Changed palace RAM')
            rows+=1
    return rows


def verify(root=v.FINAL,base=None,trial=None,*,pins=PINS,parent=v.u.FINAL,export=False):
    base=v.u.read()if base is None else base
    trial=(root/'test.sfc').read_bytes()if trial is None else trial
    check(v.apply(base)==trial,'Unexpected Robin layer')
    s.linked(root,base,trial,pins,cpu=v.old.SAMPLES)
    for key in ('cold','rush','idle','souffle','matador'):
        check(b.c.d.digest(root/'control'/key)==b.c.d.digest(root/'trial'/key),'Changed '+key)
    return dict(control=r.sha(base),trial=r.sha(trial),cpu=b.phases(root,base,trial),
                cases={k:b.sequence(root,k,export)for k in b.CASTS},
                probes=c.probes(root,base,trial,TIMES,LINES,v.PROBES,v.old.probe.ACTIVE),
                palace=c.palace(root,trial,parent,r.sha(base)),negative=c.negative())


def gallery(root):
    review=s.c.d.review
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Robin’s three spoken moves</title><style>{review.STYLE}
h3{{font-size:1.08rem}}.crop{{overflow:hidden;position:relative;aspect-ratio:5/1}}
.crop img{{width:142%;position:absolute;left:-37%;top:-389%;max-width:none;margin:0}}
summary{{cursor:pointer}}</style><main>
<small>YARMOUTH / PRIVATE BATTLE REVIEW</small><h1>Robin’s three spoken moves</h1>
<p>Thomas’s visit to Yarmouth gives Robin three ways to call out a move. Each pair shows the same moment before and after the change. Select a picture to view the full frame.</p>''']
    casts=[(key,start,i)for key,rows in b.CASTS.items()for start,i in rows]
    def pair(key,tick,i):
        frame=tick+10
        label=f'{v.old.ROWS[i][4]}! · {b.GAPS[i][0]} px each side · frame {frame:,}'
        out.append(f'<h3>{label}</h3><section>')
        for tag,name in [('control','Before'),('trial','After')]:
            card=review.pic(root,root/f'{key}-{frame}-{tag}.png',name+' · '+label)
            crop=card[card.index('<a '):card.index('</figure>')]
            out.append(card.replace('</figcaption>',f'</figcaption><div class="crop">{crop}</div>'))
        out.append('</section>')
    for i in range(3):
        current=next(case for case in casts if case[2]==i)
        pair(*current)
        casts.remove(current)
    out.append('''<p>All three names use Steam’s spelling. The mark retains its original shape with three blank pixels before it. Each speech bubble lasts 32 frames. Lightspeed uses its existing upper title without punctuation here.</p>
<details><summary>Compare the other ten calls</summary>''')
    for row in casts:
        pair(*row)
    notes=os.path.relpath(r.ROOT/'docs/sundew-robin.md',root)
    out.append(f'''</details><h2>Replay checks</h2>
<p>Thirteen calls account for 416 changed frames. The controls matched on party, battle outcome and random cursor. Five palace replays also match, including the three that caught a timing change in the first attempt.</p>
<p>Separate assisted tests exercise the original draw routine. The three new moves finish on the original scanline. Six artificial rejection probes move one scanline within the same frame.</p>
<nav><a href="results.json">Measurements</a> · <a href="{notes}">Method and limits</a></nav></main></html>''')
    return ''.join(out)


def publish(root=v.FINAL,base=None,trial=None,*,pins=PINS,parent=v.u.FINAL):
    result=verify(root,base,trial,pins=pins,parent=parent,export=True)
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
