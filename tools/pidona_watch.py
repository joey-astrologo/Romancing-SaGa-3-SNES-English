"""Stay at the bedside, hear the children's conversation and witness Muse wake."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_story as old, jonquil
from .remaster import check

q,f,h,r=old.q,old.f,old.h,old.r
ROOT=r.WORK/'pidona-watch'
GROUPS={(0x4d6310,0x4d66f8):0x560,(0x4db558,0x4db9b8):0x561}
SOURCES={67270:(0x79e0,0x7a38),67302:(0x7a7c,0x7a82),67304:(0x7a84,0x7a8f),
         67312:(0x7a9b,0x7aa5),67315:(0x7aad,0x7ab1),67322:(0x7abd,0x7ac3),
         67324:(0x7ac5,0x7acb),67327:(0x7acd,0x7ad9),67363:(0x7b38,0x7b4a),
         67381:(0x7b64,0x7b74),67393:(0x7b8c,0x7b8d),67402:(0x7baa,0x7bb9),
         67411:(0x7bc5,0x7bd8),67418:(0x7bde,0x7be8),67425:(0x7bf1,0x7c25),
         67441:(0x7c2f,0x7c47),67450:(0x7c4a,0x7c62)}
SKIP=h('4e0150')
PADDING={67302:3,67312:6,67327:7,67363:2,67381:5,67402:7}
WAIT=(67270,67304,67393,67402,67411,67418,67425,67441)


def source(cart):
    check(r.sha(cart[0x3b79de:0x3b7c65])=='48daa6c2547e4f195ed01d0bad5b20121e76332da1c96ea3c6e5a5f1d3c094bd'
          and r.sha(cart[0x437baa:0x437ce2])=='78ea2cf3b9fb7bf8a1f400228fe530c4035577412285d2e66f14d85a878f6385',
          'Changed original scene or older 67402')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 67270 and 67450 order by line').fetchall()
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    check(r.sha(json.dumps(rows,separators=(',',':')).encode())==
          'f72cc669a7edec1f15105eb1abc051fd611f505d9ec65da1178fdcd2c617e04f','Changed Steam records')
    rev.update({'べ':h('dd'),'迷':h('2315')})
    pages={}
    for n,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        a,b=SOURCES[n]
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(ja))
        if n==67450:
            raw=raw[:-1]
        check(cart[0x3b0000+a:0x3b0000+b]==raw,'JP mismatch '+str(n))
        text=''.join(en).replace('*newline',' ').replace('quickly. ','quickly.*pause').replace('good. ','good.*pause')
        if n in (67363,67381,67402):
            pages[n]=(tuple(''.join(en).replace('*pause','').split('*newline')),)
        else:
            pages[n]=tuple(f.wrap(t.strip(),n in (67270,67425))for t in text.split('*pause')if t.strip())
    return pages


def align(n,row):
    return ' '*round((144-f.batch.width(row))/8)+row if n==67363 else row


def event(base):
    check(r.sha(base)==jonquil.SHA,'Expected Jonquil')
    pages=source(base)
    original=r.rom_bytes()
    native=list(f.sfc.event_ranges(original))
    available=q.free(q.p.read())
    edits,marks,pauses,events,starts=[],[],[],{},{}
    def pc():
        return start+len(data)
    def wait():
        pauses.append((line,pc()))
        data.append(0x2c)
    for (start,stop),n in GROUPS.items():
        slot=f.slot(n)
        check(any(a<=start<stop<=b for a,b in available)and base[start:stop]==original[start-0x400000:stop-0x400000],
              'Occupied bedside range')
        check(base[slot:slot+5]==(bytes(5)if n==0x560 else h('aa7b43e27c')),'Occupied slot')
        _,_,lo,hi=native[n]
        data=bytearray()
        first=len(marks)
        for line,(a,b)in SOURCES.items():
            left,right=0x3b0000+a,0x3b0000+b
            if not lo<=left<right<=hi:
                continue
            data.extend(base[lo:left])
            starts[line]=pc()
            if line in (67304,67324,67327):
                data.append(0x24)
            if line==67418:
                data.extend(h('4f40'))
            for i,page in enumerate(pages[line]):
                if i:
                    wait()
                    data.extend(h('4f40'))
                for j,row in enumerate(page):
                    if j:
                        data.append(0x24)
                    raw=h(f.batch.pack(align(line,row),14)['encoded'])
                    marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                    data.extend(raw)
            if line==67312:
                data.append(0x24)
            data.extend(PADDING.get(line,0)*SKIP)
            if line in WAIT:
                wait()
            lo=right
        data.extend(base[lo:hi])
        events[n]=(start,pc())
        edits.append((slot,f.event_direct.SLOT.pack(start&65535,0x4d,pc()&65535)))
        data.append(0)
        check(pc()<=stop,'Overflow '+str(pc()-stop))
        bits=bytearray((len(data)+7)//8)
        for pos in marks[first:]:
            bits[(pos-start)//8]|=1<<(pos%8)
        table=q.TABLE+(start-q.FIRST)//8
        check(not any(base[table:table+len(bits)]),'Occupied marker bytes')
        edits.extend([(start,bytes(data)),(table,bytes(bits))])
    info=dict(marks=marks,events=events,pauses=pauses,edits=edits,pages=pages,starts=starts)
    q.validate_layer(q.p.read(),base,info)
    return info


def build(base):
    return q.yew.join(base,base,event(base)['edits'])
