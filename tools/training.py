"""Four training choices, the guide and three automatic notices before the army drills."""
from contextlib import closing
import sqlite3
from . import snowdrop as base, cartridge_audit, checkpoint, event_direct, batch, cartridge, sfc, teak_trade
from .remaster import check
r=base.r
pool=cartridge_audit.pool
ROOT=r.WORK/'training'/'field'
FIRST={0xaae:0x731368,0xaaf:0x7301c8}
MENU=('Start Training','Training Prep','Training Guide','Standby')
GUIDE=(('This training splits up the army','into three squads set to regroup','at a specified location.'),
       ('The heavy infantry will take the','north route, the mounted knights','will take the south route,'),
       ('and the footmen will take','the center route.'),
       ('Milord will lead the center route.',))
CARDS=(('The heavy infantry headed north','has encountered a horde of goblins!'),
       ('The mounted knights heading south','have encountered a horde of zombies!'),
       ('Unidentified enemies lie in wait','at the rendezvous point!'))
SPANS={18821:(0x3ca648,0x3ca651),18823:(0x3ca657,0x3ca660),18825:(0x3ca666,0x3ca66f),
       18827:(0x3ca675,0x3ca67c),18839:(0x3ca688,0x3ca700),18863:(0x3ca70f,0x3ca731),
       18877:(0x3ca753,0x3ca772),18891:(0x3ca794,0x3ca7c5)}
LINES={0xaae:tuple(SPANS)[:5],0xaaf:tuple(SPANS)[5:]}
# The second card draws two frames longer, the third thirteen fewer.
# Wait units are two frames. One inert step covers the remaining frame.
HOLDS=(64,63,70)


def source(cart):
    raw=cart[0x3ca642:0x3ca7de]
    check(r.sha(raw)=='482aef22175f90ed23d9fe2f01c82e35502f281730a46fab4ec0fdcf83b21077','Training script')
    check([(n,a,z)for n,_,a,z in sfc.event_ranges(cart)if n in FIRST]==
          [(0xaae,0x3ca642,0x3ca700),(0xaaf,0x3ca700,0x3ca7de)],'Training boundaries')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyph={bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')}
        glyph.update({bytes.fromhex(k):v for k,v in
                      [('213d','説'),('238d','歩'),('22a2','央'),('2363','点'),('24','\n'),('2c','⏸')]})
        texts=[*(x+'\n' for x in MENU[:3]),MENU[-1],'⏸'.join(' '.join(x)for x in GUIDE)+'⏸',
               *('\n'+' '.join(x) for x in CARDS)]
        check(len(texts)==len(SPANS) and len(CARDS)==len(HOLDS)==3,"Training record count")
        for (line,(a,z)),text in zip(SPANS.items(),texts):
            ja,en=db.execute('select ja,en from messages where line=?',(line,)).fetchone()
            actual=''
            while a<z:
                code=cart[a:a+(2 if cart[a]<36 else 1)]
                actual+=glyph[code]
                a+=len(code)
            # Japanese SFC omits two final stops and continues directly after a pause.
            check(actual==ja.replace('へ','ヘ').replace('⏸\n','⏸').replace('ます。','ます').replace('部隊です。','部隊です'),
                  f'Training Japanese {line} {actual!r}')
            check(text==en.replace('⏸\n','⏸').replace('⏸ ','⏸'),f'Training Steam {line}')


def centered(text):
    return ' '*round((208-batch.width(text))/8)+text


def scripts(cart):
    source(cart)
    for event,first in FIRST.items():
        data=bytearray()
        marks=[]
        def row(text):
            blocks=(batch.width(text)+15)//16
            packed=batch.pack(text,14)
            start=len(data)
            for block in cartridge.encode_blocks(text,blocks,batch.FONT,limit=14):
                marks.append(first+len(data))
                data.extend(block)
            check(data[start:].hex()==packed['encoded'],'Training blocks')
            return blocks
        if event==0xaae:
            for i,text in enumerate(MENU):
                if i: data.append(0x24)
                data.append(0x26)
                draws=row(' '*16+text)
                pad=(9,9,9,11)[i]-draws
                check(pad>=0,'Training menu delay')
                data.extend(bytes.fromhex('4e01ff')*pad)
            data.extend(cart[0x3ca67c:0x3ca688])
            for i,page in enumerate(GUIDE):
                if i: data.extend(bytes.fromhex('4f40'))
                for j,text in enumerate(page):
                    if j: data.append(0x24)
                    row(text)
                data.append(0x2c)
        else:
            pc=0x3ca700
            for line,card,hold in zip(LINES[event],CARDS,HOLDS):
                a,z=SPANS[line]
                data.extend(cart[pc:a])
                for text in card:
                    data.append(0x24)
                    row(centered(text))
                check(cart[z:z+4]==bytes.fromhex('4f0c2b40'),'Training timer')
                if line==18891: data.extend(bytes.fromhex('4e01ff'))
                data.extend(cart[z:z+3])
                data.append(hold)
                pc=z+4
            data.extend(cart[pc:0x3ca7de])
        yield event,first,bytes(data),marks


def changes(cart):
    check(r.sha(cart)==base.SHA,'Training parent')
    gaps=cartridge_audit.survey(cart)['73']['ranges']
    edits=[]
    for event,start,data,marks in scripts(cart):
        end=start+len(data)
        check(any(a<=start<end<z for a,z in gaps),'Training placement')
        pos=0x410000+5*event
        check(cart[pos:pos+5]==bytes(5),'Training selector')
        edits.extend([(pos,event_direct.SLOT.pack(start&65535,start>>16,end&65535)),(start,data+b'\0')])
        edits.extend(pool.map_edits(cart,start,end,marks))
    return [(a,cart[a:a+len(d)],d)for a,d in edits]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,pick):
    return ROOT/r.sha(cart)[:8]/str(pick)


def capture(cart,picks=range(4)):
    for pick in picks:
        teak_trade.capture(folder(cart,pick),cart,script='training.lua',extra={'RS_PICK':str(pick)})
