"""Katarina takes the key, checks the cells and hides it for later."""
from contextlib import closing
import json
import re
import sqlite3
from . import sfc, yew, yew_loanne as engine, pidona_home as home, salsify as marker, clover, iris as i
from .remaster import check

r,h=i.r,bytes.fromhex
ROOT=r.WORK/'lilac-key'
PARENT=i.SHA
START,END=0x53b120,0x53b358
NATIVE={0x40e:(0x3b0c4b,0x3b0c74),0x40f:(0x3b0c74,0x3b0c86),
        0x410:(0x3b0c86,0x3b0ccc),0x411:(0x3b0ccc,0x3b0ce5)}
PAGES={
    62777:(0xc51,0xc67,(('This key for the','palace dungeon'),('may just come in handy.',))),
    62796:(0xc7f,0xc86,(('Good. Just where I','need you to be.'),)),
    62810:(0xc9b,0xcc7,(("If I'm captured, they'll",'probably stuff me in','this dreadful cell.'),
                        ('My best bet is to hide','the key here.'))),
    62830:(0xcd2,0xce5,(('All that remains now is','to wait for them to','make their move.'),)),
}
RECORDS=list(PAGES)


def parent():
    base=(i.FINAL/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Iris')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 62777 and 62830 order by line').fetchall()
        rev=sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev.update({'牢':h('2371'),'隠':h('214e')})
    check([v[0]for v in rows]==RECORDS,'Missing dungeon lines')
    for n,j,e in rows:
        a,b,pages=PAGES[n]
        raw=b''.join(sfc.control(k)or rev[k]for k in sfc.symbols(json.loads(j)))
        words=''.join(json.loads(e)).replace('*newline',' ').replace('*pause','').strip()
        check(base[0x3b0000+a:0x3b0000+b]==raw.rstrip(h('2c')) and
              words==' '.join(line for page in pages for line in page),'Changed dungeon line '+str(n))


def guard(base):
    stock=r.rom_bytes()
    table=marker.TABLE
    check(all(r.sha(base[a:b])==sha for a,b,sha in clover.READERS[1:])and
          r.sha(base[table:table+0x2ec])=='b7c3bfb4340c7cf761ccd349030d65d645a5f1561ba81f06f200f27f9d797fc0',
          'Changed key reader')
    check(base[0x3b0c4b:0x3b0ce5]==stock[0x3b0c4b:0x3b0ce5],'Different cell commands')
    check(r.sha(base[START:END])=='53ca055b74ace795e3270797c60b9fcec509ccd0e7908787cc854bad096db3af'and
          base[START:END]==base[START-0x400000:END-0x400000]==stock[START-0x400000:END-0x400000],
          'Occupied key area')
    check(not any(base[table+(START-marker.LOW)//8:table+(END-marker.LOW)//8]),'Occupied key marker')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        check(not START<=int.from_bytes(match[1],'little')<END,'Occupied key reference '+hex(match.start()))
    for n in range(3072):
        a,bank,z=engine.event_direct.SLOT.unpack_from(base,home.slot(n))
        if n in NATIVE:
            check(a==bank==z==0,'Occupied dungeon event')
        check((bank<<16|z)<START or (bank<<16|a)>=END,'Dungeon overlap')


def event(base):
    guard(base)
    source(base)
    data=bytearray()
    bits=bytearray((END-START)//8)
    edits,events,marks,waits=[],{},[],{}
    for (k,(lo,hi)),(n,(a,b,pages))in zip(NATIVE.items(),PAGES.items()):
        start=START+len(data)
        data.extend(base[lo:0x3b0000+a])
        for j,page in enumerate(pages):
            if j:
                if k==0x410:
                    data.extend(h('4e0150')*2)
                waits[k]=START+len(data)
                # The key sentence keeps its Japanese mid-sentence pause.
                # Start the second thought in 410 with a clean window.
                data.extend(h('2c24'if k==0x40e else '2c4f40'))
            for row,line in enumerate(page):
                if row:
                    data.append(0x24)
                count=(engine.batch.width(line)+15)//16
                check(1<=count<=9,'Too wide for cell')
                for block in engine.cartridge.encode_blocks(line,count,engine.batch.FONT,limit=9):
                    marks.append(START+len(data))
                    bits[len(data)//8]|=1<<(len(data)%8)
                    data.extend(block)
        # Match the native sound and flag writes after the last row.
        data.extend(h('4e0150')*{0x40e:2,0x410:3}.get(k,0))
        data.extend(base[0x3b0000+b:hi])
        end=START+len(data)
        check(end<END,'Dungeon overflow')
        events[k]=(start,end)
        edits.append((home.slot(k),engine.event_direct.SLOT.pack(start%65536,0x53,end%65536)))
        data.append(0)
    edits.extend([(START,bytes(data)),(marker.TABLE+(START-marker.LOW)//8,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,waits=waits)


def build(base):
    return yew.join(base,base,event(base)['edits'])
