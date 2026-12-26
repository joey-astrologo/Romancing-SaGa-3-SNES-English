"""Optional 553. Keep the speaker and the following apology in the native reader."""
from contextlib import closing
import json
import re
import sqlite3
from . import foxglove as g
from .remaster import check

a,f,r,h=g.a,g.f,g.r,g.h
FIRST,STOP=0x4f9a50,0x4f9c60
PAGES={66775:(("There's no need for alarm,","Charl. I know them."),
              ("I was just telling Lady Muse","about our adventures.")),
       66787:(("Please come in.","I can't remember the last","time I've had so many visitors."),)}
SOURCE={66775:(0x3b755a,0x3b7595),66787:(0x3b7599,0x3b75c7)}


def event(base):
    check(r.sha(base)==a.SHA,'Expected Anemone')
    data=bytearray()
    marks,pauses=[],[]
    pos=0x3b750a
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (66775,66787) order by line').fetchall()
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev.update({'へ':h('9e'),'一':h('e5')})
    check([n for n,_,_ in rows]==list(SOURCE),'Missing invitation')
    for n,j,e in rows:
        lo,hi=SOURCE[n]
        cells=json.loads(j)
        if n==66775:
            # Native Japanese wraps automatically after "Charl".
            check(cells[1]=='*newline','Changed break')
            del cells[1]
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(cells))
        check(raw==base[lo:hi],'Wrong Japanese '+str(n))
        chunks=[' '.join(part.split())for part in ''.join(json.loads(e)).replace('*newline',' ').split('*pause')if part.strip()]
        check(chunks==[' '.join(page)for page in PAGES[n]],'Wrong English '+str(n))
        data.extend(base[pos:lo])
        for i,page in enumerate(PAGES[n]):
            if i:
                data.extend(h('4f40'))
            for j,line in enumerate(page):
                if j:
                    data.append(0x24)
                raw=h(f.batch.pack(line,14)['encoded'])
                marks.extend(FIRST+len(data)+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                data.extend(raw)
            pauses.append(FIRST+len(data))
            data.append(0x2c)
        pos=hi
    data.extend(base[pos:0x3b75f6])
    check(FIRST+len(data)<STOP,'Invitation overflow')
    return a.finish(base,0x553,FIRST,data,marks,pauses=pauses)


def build(base):
    return g.p.q.yew.join(base,base,event(base)['edits'])
