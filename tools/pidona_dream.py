"""Old Town residents, Charl's party offer and the dream arrival."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_story as previous
from .remaster import check

q,f,h,r=previous.q,previous.f,previous.h,previous.r
ROOT=r.WORK/'pidona-dream'
PARENT='363577c1988ae314657fc542d9f4868ea94f1c284018f1bddf5cec9308f3e4e8'
GROUPS={(0x4dd998,0x4ddbd0):(0x570,),
        (0x4ddbe8,0x4ddda8):(0x567,),
        (0x4df330,0x4df6a8):(0x574,0x575,0x576,0x577),
        (0x4df7b0,0x4dfba8):(0x578,0x579,0x57a,0x57b)}
SOURCES={67609:(0x7de0,0x7dfe),67622:(0x7e0b,0x7e12),67624:(0x7e13,0x7e16),
         67948:(0x8048,0x804d),67954:(0x8059,0x8084),
         68131:(0x821a,0x8236),68142:(0x823b,0x8267),68153:(0x826d,0x8283),
         68162:(0x8289,0x82a1),68172:(0x82a6,0x82d2),68181:(0x82d2,0x8321),
         68197:(0x8321,0x8354),68211:(0x8354,0x8370)}
WIDE=(68142,68172,68181,68197,68211)


def source(base):
    check(r.sha(base[0x3b7ddf:0x3b8370])=='0268b5f4388371427df0dfb94e518e5daf2d16ede6437fb7f12498871b5cd4ee',
          'Changed original script')
    pages={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in(67609,67622,67624,67948,67954) '
                        'or line between 68131 and 68211 order by line').fetchall()
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    check(r.sha(json.dumps(rows,separators=(',',':')).encode())==
          'c4258189b68688b181bcf0c63765a212bf4ede84767d04dfe3737950f97a325c','Changed Steam records')
    rev.update({'へ':h('9e'),'一':h('e5'),'番':h('2222')})
    for n,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(ja))
        if n in (67609,68197,68211):
            raw=raw[:-1]
        a,b=SOURCES[n]
        check(raw.replace(b'$',b'')==base[0x3b0000+a:0x3b0000+b].replace(b'$',b''),'Japanese mismatch '+str(n))
        text=''.join(en).replace('*newline',' ')
        pages[n]=tuple(f.wrap(t.strip(),n in WIDE)for t in text.split('*pause')if t.strip())
    return pages


def event(base):
    check(r.sha(base)==PARENT,'Expected Marigold')
    pages=source(base)
    original=r.rom_bytes()
    native=list(f.sfc.event_ranges(original))
    available=q.free(q.p.read())
    edits,marks,pauses,events=[],[],[],{}
    def pc():
        return start+len(data)
    for (start,stop),ids in GROUPS.items():
        check(any(a<=start<stop<=b for a,b in available) and base[start:stop]==original[start-0x400000:stop-0x400000],
              'Occupied dream region')
        data=bytearray()
        first=len(marks)
        for n in ids:
            slot=f.slot(n)
            check(base[slot:slot+5]==bytes(5),'Occupied event')
            _,_,lo,hi=native[n]
            begin=pc()
            for line,(a,b)in SOURCES.items():
                left,right=0x3b0000+a,0x3b0000+b
                if not lo<=left<right<=hi:
                    continue
                data.extend(base[lo:left])
                for i,page in enumerate(pages[line]):
                    if i:
                        data.extend(h('4f40'))
                    for j,row in enumerate(page):
                        if j:
                            data.append(0x24)
                        raw=h(f.batch.pack(row,14)['encoded'])
                        marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                        data.extend(raw)
                    if i+1<len(pages[line])or line==67954:
                        pauses.append((line,pc()))
                        data.append(0x2c)
                if line==67622:
                    data.append(0x24)
                lo=right
            data.extend(base[lo:hi])
            events[n]=(begin,pc())
            edits.append((slot,f.event_direct.SLOT.pack(begin&65535,0x4d,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Overflow '+str(pc()-stop))
        bits=bytearray((len(data)+7)//8)
        for pos in marks[first:]:
            bits[(pos-start)//8]|=1<<(pos%8)
        table=q.TABLE+(start-q.FIRST)//8
        check(not any(base[table:table+len(bits)]),'Occupied marker bytes')
        edits.extend([(start,bytes(data)),(table,bytes(bits))])
    info=dict(marks=marks,events=events,pauses=pauses,edits=edits,pages=pages)
    q.validate_layer(q.p.read(),base,info)
    return info


def build(base):
    return q.yew.join(base,base,event(base)['edits'])
