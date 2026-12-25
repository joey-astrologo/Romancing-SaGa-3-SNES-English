"""Identify untranslated dialogue in the shared storm and camp openings."""
from contextlib import closing
from itertools import groupby
import sqlite3
import json
from . import sage as s
from .remaster import check

r=s.r
RANGES={0x840:(0x447046,0x44729a),0x842:(0x3c0ea1,0x3c1149),
        0x844:(0x3c118c,0x3c12e6),0x845:(0x3c12e6,0x3c1399)}
ROUTES={'katarina':('extra/katarina/opening.tsv',4),'mikhail':('extra/mikhail/opening.tsv',4),
        'monika':('routes/monika/dialogue.tsv',3)}


def source(image):
    sfc=s.t.k.tav.sfc
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 58412 and 59057 order by line').fetchall()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check(len(rows)==37 and r.sha(json.dumps(rows).encode())=='cfe9bb502ee47e0f17e36f962ee1da08002799695d2fe5c3c8f5d00386fee2ff',
          'Changed opening records')
    rev.update({k:bytes.fromhex(v)for k,v in {'一':'e5','*place $08':'3b08','忘':'2351','へ':'9e','べ':'dd',
                                             '討':'2372','伐':'23f0','征':'23c4','軽':'23be'}.items()})
    result={}
    for line,ja,en in rows:
        if line in (58427,58455,58433):
            continue
        scene=0x840 if line<=58565 else 0x842 if line<=58857 else 0x844 if line<=59020 else 0x845
        lo,hi=RANGES[scene]
        raw=b''.join(sfc.control(c)or rev[c]for c in sfc.symbols(json.loads(ja)))
        # Only normalize the Japanese layout for comparison with the cartridge.
        if line in (58414,58549,58565,58629):
            check(raw[0]==0x24,'Missing initial break')
            raw=raw[1:]
        if line==58549:
            check(raw.endswith(b'\xe7\x2c'),'Changed final punctuation')
            raw=raw[:-2]+b'\x2c'
        if line in (58540,58680,58851,58857):
            check(raw[-1]==0x2c,'Missing Steam pause')
            raw=raw[:-1]+(b'\x24\x2c' if line in (58540,58680)else b'')
        check(raw and image.count(raw,lo,hi)==1,f'Ambiguous opening line {line}')
        at=image.index(raw,lo,hi)
        result[line]=dict(event=scene,start=at,end=at+len(raw),english=[c for c in json.loads(en)if c],holds={})
    return result


def verify(root=s.FINAL):
    records=source(s.read())
    for actor,(name,col)in ROUTES.items():
        path=root/name
        check((path.parent/'sha256.txt').read_text().strip()==s.SHA,'Different opening image')
        rows=(line.split()for line in path.read_text().splitlines())
        for (scene,ptr),group in groupby(rows,key=lambda x:(int(x[1],16),int(x[2],16))):
            if scene not in RANGES:
                continue
            span=list(group)
            pc=ptr-0xc00000 if ptr>=0xc00000 else ptr
            lo,hi=RANGES[scene]
            if len(span)<4 or not lo<=pc<hi or int(span[0][col],16)!=hi&65535:
                continue
            for info in records.values():
                if info['event']==scene and info['start']<=pc<info['end']:
                    info['holds'].setdefault(actor,[]).append((pc,int(span[0][0]),int(span[-1][0])))
    return records


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
