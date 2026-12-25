"""Width study for four Thomas notices, separate from all patch generation."""
from base64 import b64encode
from contextlib import closing
import sqlite3
from . import gain_linden as previous, oregano_battle as o, rosemary_battle as b
from .remaster import check

REVIEW=b.ROOT/'review'
SOURCE={326:('技の力がアップ！','SP Increased!'),330:('槍・小剣が\nレベルアップ！','Spear/Shortsword\nLevel Up!'),
        331:('弓が\nレベルアップ！','Bow\nLevel Up!')}
FRAMES={57825:(331,39,106,208),61125:(326,167,92,222),65275:(331,39,106,208),104700:(330,167,78,222)}
OLD={326:b.w.GAIN,330:previous.LABELS[2]+' Up!',331:previous.LABELS[3]+' Up!'}
SPANS={326:120,330:previous.GEOMETRY[previous.CELLS[2]][2],331:previous.GEOMETRY[previous.CELLS[3]][2]}


def widths():
    with closing(sqlite3.connect((b.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for key,target in SOURCE.items():
            check(db.execute("select ja,en from strings where category='system' and id=?",(key,)).fetchone()==target,
                  'Unexpected local Steam notice')
    w=b.w.batch.width
    return {k:(w(OLD[k]),w(text.replace('\n',' ')),SPANS[k],tuple(map(w,text.splitlines())))
            for k,(_,text)in SOURCE.items()}


def sample(text,width):
    rows=text.splitlines()
    height=len(rows)*16
    dots=[]
    for n,line in enumerate(rows):
        pixels,w=b.w.latin.compose(line,b.w.batch.FONT)
        for x,y in sorted(pixels):
            dots.append(f'M{x+(width-w)//2},{y+16*n}h1v1h-1z')
    path=''.join(dots)
    return f'''<svg width="352" viewBox="-20 0 176 {height}" role="img" aria-label="{text}" shape-rendering="crispEdges">
<rect width="{width}" height="{height}" fill="#786959"/><path fill="#181818" d="{path}"/></svg>'''


def gallery(root=REVIEW):
    measures=widths()
    root.mkdir(parents=True,exist_ok=True)
    html=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Thomas · Remaining growth notices</title>
<style>body{max-width:980px;margin:3% auto;background:#12232b;color:#e8ece7;font:17px/1.5 system-ui;padding:1em}
h2{color:#93dbbd}section{display:flex;gap:1.5em;flex-wrap:wrap}img{width:min(100%,448px);image-rendering:pixelated}
p{max-width:50em}figure{margin:0}figcaption{margin-bottom:.4em}svg{max-width:100%}</style>
<h1>Thomas · Remaining growth notices</h1><p>The left pictures are actual Japanese notices from the controller replay.
The swatches show Bold measurements only. Their brown strips use the prior English renderer’s available width.
Ink outside a strip indicates overflow. The two-line examples would require a taller panel. No proposed notice is installed.</p>''']
    z=o.m.q.n.z
    check(b.r.sha((b.PROOF/'control'/'frames.tsv').read_bytes())==b.FRONT[0],'Changed source pictures')
    pins={int(t):sha for t,x,y,sha in (line.split()for line in (b.PROOF/'control'/'frames.tsv').read_text().splitlines())}
    seen=[]
    for t,raw in z.stream(b.PROOF/'control'/'screens.z',114688,b.frames.STEPS):
        if t not in FRAMES:
            continue
        key,y,left,right=FRAMES[t]
        check(pins[t]==b.r.sha(raw),'Detached notice picture')
        line=raw[512*y:512*(y+1)]
        check(line[2*left:2*right]==b.h('4b7b')*(right-left) and
              all(line[2*x:2*x+2]!=b.h('4b7b')for x in (left-1,right)),'Different available width')
        path=root/f'{t}.png'
        z.gate.a.CORE.png(path,raw,256,224,512,2)
        png=b64encode(path.read_bytes()).decode()
        seen.append(t)
        old,exact,span,parts=measures[key]
        text=SOURCE[key][1]
        single=text.replace('\n',' ')
        html.append(f'''<h2>{single} · frame {t:,}</h2><p>Steam system {key}. The flat background is {right-left} pixels wide.
The earlier renderer reserves {span} pixels for text.</p><section><figure>
<figcaption>Controller replay</figcaption><img src="data:image/png;base64,{png}" alt="Original at frame {t}"></figure>
<div><p>Prior wording · {old} px</p>{sample(OLD[key],span)}<p>Steam on one line · {exact} px</p>{sample(single,span)}''')
        if len(parts)>1:
            html.append(f'<p>Original Steam break · {parts[0]} and {parts[1]} px</p>{sample(text,span)}')
        note={326:'SP would fit. Earlier battle notices and the status panel use WP.',
              331:'Both one-line versions fit the recorded panel.',
              330:'The full line exceeds the text span by 15 pixels and even the flat background by 7 pixels.'}
        html.append(f'</div></section><p>{note[key]}</p>')
    check(seen==list(FRAMES),'Missing growth case')
    (root/'index.html').write_text('\n'.join(html)+'</html>\n')
    return measures
