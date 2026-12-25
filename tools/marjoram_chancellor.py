"""Locate every Steam passage spoken at the bedroom door in Loanne."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from unittest.mock import patch
from . import fennel as f, story_map
from .remaster import check

r=f.r
ROOT=r.WORK/'marjoram/door'
LO,END=0x3b0800,0x3b08b4
LINES=(62342,62348,62358,62364)
STOPS=(0x849,0x85c,0x87f,0x889,0x8a7)
TICKS=(8460,8490,8550,8580,8640)


def passages(image):
    block=image[LO:END]
    check(r.sha(block)=='6d36333225301daa98e347049def3c182cd360b142a44f542da4735bbc013832',
          'Changed chancellor scene')
    sfc=f.t.k.tav.sfc
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 62342 and 62364 order by line').fetchall()
        glyphs=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check(tuple(row[0]for row in rows)==LINES,'Missing source lines')
    records={}
    pauses=[]
    for key,ja,en in rows:
        raw=b''.join(sfc.control(c)or glyphs[c] for c in sfc.symbols(json.loads(ja)))
        # Steam starts 62364 with a line break. SFC starts after a speaker change.
        if key==62364:
            check(raw.startswith(b'\x24') and block[0x80]==0x29,'Unexpected last speaker')
            raw=raw[1:]
        check(block.count(raw)==1,'Ambiguous line '+str(key))
        start=LO+block.index(raw)
        pauses.extend((start+i)&65535 for i,v in enumerate(raw)if v==0x2c)
        records[key]=dict(start=start,end=start+len(raw),english=''.join(filter(None,json.loads(en))))
    check(tuple(pauses)==STOPS and records[62364]['end']==0x3b08a8,'Changed door waits')
    return records


def worker():
    image=Path('test.sfc').read_bytes()
    check(r.sha(image)==f.SHA,'Wrong Fennel cartridge')
    shots={t:'page'+str(i)for i,t in enumerate(TICKS,1)}
    shots[9010]='after'
    with patch.dict(story_map.core.NATURAL,{'field-katarina':shots}):
        story_map.worker('katarina')


def verify(folder=ROOT):
    records=passages(f.read())
    lines=(folder/'opening.tsv').read_bytes().splitlines()
    old=(f.FINAL/'extra/katarina/opening.tsv').read_bytes().splitlines()
    check((folder/'test.sfc').read_bytes()==f.read() and len(lines)==8010 and old[:8010]==lines,
          'Wrong chancellor route')
    for n,(tick,pos)in enumerate(zip(TICKS,STOPS),1):
        check(lines[tick-1000].split()==[str(tick).encode(),b'400',f'FB{pos:04X}'.encode(),b'7',b'08B4']
              and (folder/f'page{n}.png').is_file(),'Missing pause '+str(n))
    names=['after.png',*(f'page{n}.png'for n in range(1,6))]
    check(r.sha(b''.join((folder/k).read_bytes()for k in names))==
          '90810e721724146bd22b426d396dbc52a9716a569b734495011f109900e56af4','Changed door captures')
    check(r.sha(json.dumps(records,sort_keys=True).encode())==
          'aaf667771ef538de90c73e9c804228bfbab24656cec481e10ce0d257affc51dc','Changed Steam text')
    return records


def gallery(folder=ROOT):
    from html import escape
    from .fennel_preview import STYLE,pic
    rows=verify(folder)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · The chancellor at the door</title><style>{STYLE}</style>
<main><small>MARJORAM / SOURCE REVIEW</small><h1>The chancellor at the door</h1>
<p>After the decoy scene, Katarina meets the chancellor. Fennel still plays this exchange in Japanese.
The English captions come from Steam. Each picture shows an original pause.</p>''']
    for i,(line,record)in enumerate(rows.items()):
        text=record['english'].strip().removesuffix('*pause').replace('*NPCname $06','Monika')
        parts=[escape(x.strip()) for x in text.replace('*newline',' ').split('*pause')]
        page.append(f'<h2>Steam {line}</h2><p>'+ ' <small> / </small> '.join(parts)+'</p><section>')
        for n in ([4,5]if i==3 else [i+1]):
            page.append(pic(folder,folder/f'page{n}.png',f'Pause {n} · tick {TICKS[n-1]:,}'))
        page.append('</section>')
    page.append('<p>The final Steam entry begins with an extra line break. After it, the entire Japanese text matches the cartridge. The tracker counts none of these four entries as translated yet.</p></main></html>')
    (folder/'index.html').write_text(''.join(page))


if __name__=='__main__':
    worker()
