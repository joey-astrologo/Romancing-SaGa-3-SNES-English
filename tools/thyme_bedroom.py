"""Map the untranslated part of event 4DD against the verified Thyme guest walk."""
from contextlib import closing
import json
import sqlite3
from . import thyme as t
from .remaster import check

r=t.r
START,LIMIT=0x427796,0x427912
# Offsets in the relocated script. Each pointer is the end of a rendered
# page in the event trace. 45974 ends in a timed wait instead of a pause.
PAGES={45974:(0x427881,(0x42788c,)),45990:(0x4278a4,(0x4278b0,)),
       46000:(0x4278b6,(0x4278be,0x4278d2)),46010:(0x4278d7,(0x4278e0,)),
       46020:(0x4278ef,(0x4278ff,0x42790f))}


def source(image):
    check(r.sha(image[START:LIMIT])=='b504d027b08198fe84f31176d2e8c5b2025aef36e2a8fc6cd5f47170e766e451',
          'Changed bedroom script')
    sfc=t.k.tav.sfc
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 45974 and 46020 order by line').fetchall()
        reverse=sfc.reverse({bytes.fromhex(code):glyph for code,glyph in db.execute('SELECT code,glyph FROM glyphs')})
    check(r.sha(json.dumps(rows).encode())=='fda4e845c21c647aa37bdded6cabb7972135c8e59c6957ddf22ed84a13a485e1',
          'Changed bedroom wording')
    result={}
    for line,ja,en in rows:
        japanese=b''.join(sfc.control(c)or reverse[c] for c in sfc.symbols(json.loads(ja)))
        at,points=PAGES[line]
        check(image.count(japanese,START,LIMIT)==1 and image.startswith(japanese,at),'Wrong bedroom position')
        end=at+len(japanese)
        cells=[c for c in json.loads(en) if c]
        if line==45974:
            check(image[end:end+2]==bytes.fromhex('2b40') and points==(end+2,) and '*pause' not in cells,
                  'Wrong automatic wait')
        else:
            check(cells.count('*pause')==len(points) and all(image[pos]==0x2c for pos in points),
                  'Wrong number of manual pauses')
        result[line]=dict(start=at,end=end,english=cells)
    return result


def verify():
    result=source(t.read(t.ALIGNED))
    path=t.ALIGNED/'castle/trial/field.tsv'
    check(r.sha(path.read_bytes())=='51b2390716ad8e7548f1bdb9c5785f36702c2ce924303548dd9a98667e90ef70',
          'Different guest walk')
    rows=[row.split() for row in path.read_text().splitlines()]
    for line,(_,points)in PAGES.items():
        waits=[]
        for pos in points:
            ticks=[int(v[0])for v in rows if v[1]=='4DD' and v[5]==f'{pos:06X}' and v[6]=='7912']
            check(ticks and ticks==list(range(ticks[0],ticks[-1]+1)),'Missing bedroom wait')
            waits.append((ticks[0],ticks[-1]))
        result[line]['waits']=waits
    return result


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
