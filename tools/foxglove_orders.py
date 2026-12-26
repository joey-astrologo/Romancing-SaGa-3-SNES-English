"""The artisan’s workshop assignment after Pidona event 521."""
from contextlib import closing
import sqlite3
import json
from . import foxglove_craft_check as c, flax
from .remaster import check

t,r=c.t,c.r
f,p=t.f,t.p
ROOT=t.ROOT.parent/'orders'
FIRST,STOP=0x75a3f8,0x75ada0
# End addresses exclude the original pause or option separator.
WORDS={27393:(0x3c9b68,0x3c9b74),27395:(0x3c9b76,0x3c9b82),27405:(0x3c9b95,0x3c9b9a),
       27416:(0x3c9ba9,0x3c9bd9),27432:(0x3c9bed,0x3c9bf2),27443:(0x3c9c01,0x3c9c31)}
SCRIPTS={0xa71:(27393,27395,27405),0xa72:(27416,),0xa73:(27432,),0xa74:(27443,)}


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        reverse=f.sfc.reverse({t.h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        msgs=db.execute('select line,ja_cells,en_cells from messages where line between 27393 and 27443 order by line').fetchall()
    check([i for i,j,e in msgs]==list(WORDS),'Changed assignment lines')
    rows={}
    for line,j,e in msgs:
        lo,hi=WORDS[line]
        cells=json.loads(j)
        tail='*newline'if line==27393 else ''if line==27395 else'*pause'
        if tail:
            check(cells.pop()==tail,'Missing native break')
        expected=b''.join(f.sfc.control(x)or reverse[x]for x in f.sfc.symbols(cells))
        check(cart[lo:hi]==expected,f'Wrong Japanese {line} {expected.hex()}')
        words=''.join(json.loads(e))
        check(words.endswith(tail),'Missing English break')
        text=words.removesuffix(tail).replace('*newline',' ')
        # Keep the sentence boundary on its own line for both full workshops.
        rows[line]=tuple(row for phrase in words.removesuffix(tail).split('*newline')
                         for row in f.wrap(phrase,True))
        check(' '.join(rows[line])==text,'Changed English')
    return rows


CALLERS={0x2e:0xf3,0x521:0xf7,0x710:0xf5,0x723:0xf4,0x730:0xf6}


def callers(cart):
    raw=r.rom_bytes()
    calls={}
    for event,_,lo,hi in f.sfc.event_ranges(raw):
        if hi-lo<6 or raw[hi-3:hi]!=t.h('320a71'):
            continue
        _,bank,end=f.event_direct.SLOT.unpack_from(cart,f.slot(event))
        if bank:
            check(event==0x521 and bank==0x75,'Unexpected relocated caller')
            hi=(bank<<16)+end
        marker=cart[hi-5]
        check(cart[hi-6:hi]==bytes([0x35,marker,0x88,0x32,0x0a,0x71]),'Changed artisan caller')
        calls[event]=marker
    check(calls==CALLERS,'Different artisan calls')
    return calls


def event(cart,*,timed=True):
    check(r.sha(cart)==flax.SHA,'Wrong artisan parent')
    callers(cart)
    rows=source(cart)
    raw=r.rom_bytes()
    free=p.free(t.n.read())
    check((t.FIRST,STOP)in free and cart[FIRST:STOP]==raw[FIRST-0x400000:STOP-0x400000],'Occupied orders space')
    bounds={n:(a,b)for n,_,a,b in f.sfc.event_ranges(raw)if n in SCRIPTS}
    marks,events,edits,paths=[],{},[],{}
    data=bytearray()
    for n,lines in SCRIPTS.items():
        lo,end=bounds[n]
        check(cart[lo:end]==raw[lo:end] and cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied orders script')
        start=FIRST+len(data)
        for line in lines:
            a,b=WORDS[line]
            check(lo<=a<b<=end,'Incorrect ranges')
            data.extend(cart[lo:a])
            lo=b
            limit=14 if line in (27416,27443)else 8
            paths[line]=[]
            for i,row in enumerate(rows[line]):
                if i:
                    data.append(0x24)
                count=(f.batch.width(row)+15)//16
                check(1<=count<=limit,'Long line')
                for block in t.n.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit):
                    marks.append(FIRST+len(data))
                    paths[line].append(marks[-1])
                    data.extend(block)
            # Keep the original menu and short-reply advance frames.
            if timed:
                data.extend(t.h('4e0150')*{27395:4,27416:5,27432:2}.get(line,0))
        data.extend(cart[lo:end])
        stop=FIRST+len(data)
        events[n]=(start,stop)
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,stop&65535)))
        data.append(0)
    check(FIRST+len(data)<=STOP,'Orders overflow')
    offset=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[offset:offset+len(bits)]==bytes(len(bits)),'Occupied upper marks')
    edits.extend([(FIRST,bytes(data)),(offset,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,rows=rows,paths=paths)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
