"""House Claudius history and the opposite guest room at the Thomas household."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_order as order, rosehip
from .remaster import check

q,f,h,r=order.q,order.f,order.h,order.r
ROOT=r.WORK/'pidona-house'
PARENT=rosehip.SHA
START,STOP=0x4db9d0,0x4dc540
SOURCES={65321:(0x6393,0x63be),65341:(0x63c7,0x63e5),65348:(0x63e6,0x63fa),
         65356:(0x63fd,0x6400),65358:(0x6401,0x6408),65368:(0x6412,0x6453),
         65379:(0x6453,0x6584),65433:(0x6598,0x66af),65487:(0x66ba,0x66e3),
         65502:(0x66e7,0x66fd),65509:(0x66fe,0x670d)}
WIDE=(65368,65379,65433)
EXPLICIT=(65341,65348,65379,65433)
FLASH=h('4f0d110648000337c9fa4f45000115051d131704')


def parent():
    return rosehip.read()


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 65321 and 65509 order by line').fetchall()
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    rev.update({'一':h('e5'),'徒':h('2190'),'伏':h('23e7'),'没':h('2378')})
    check(r.sha(json.dumps(rows,separators=(',',':')).encode())==
          '460a79f2b8883bcfac1ff82d79ecb00c18c9a0600578daeed1b8f938f17d7399','Changed Steam')
    pages={}
    for n,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        if n==65321:
            check(ja[5:7]==['*NPCname $03',';トーマス'],'Missing Thomas reference')
            del ja[6]
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(ja))
        a,b=SOURCES[n]
        if n in (65321,65487):
            raw=raw[:-1]
        check(raw.replace(b'$',b'')==base[0x3b0000+a:0x3b0000+b].replace(b'$',b''),'JP mismatch '+str(n))
        text=''.join(en).replace('*newline',' ')
        pages[n]=tuple(f.wrap(t,n in WIDE)for t in text.split('*pause')if t.strip())
    return pages


def event(base):
    check(r.sha(base)==PARENT,'Expected Rosehip')
    check(r.sha(base[0x3b636b:0x3b670d])=='07424287c9d7510b97e652220d2c608d227cd0f9258176ff157bd6452bb0494b'
          and base[0x3b6584:0x3b6598]==FLASH,'Changed family story')
    pages=source(base)
    table=q.TABLE+(START-q.FIRST)//8
    native=r.rom_bytes()
    check((START,STOP)in q.free(q.p.read())and base[START:STOP]==native[START-0x400000:STOP-0x400000]
          and not any(base[table:table+(STOP-START)//8]),'Occupied story region')
    for pc in q.references(base):
        check(not START-8<=pc<STOP+8,'Existing operand near story')
    for n in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(base,f.slot(n))
        check(bank!=0x4d or hi<=START%65536 or lo>=STOP%65536,'Existing 4D script')
    events,pauses,marks,edits={},[],[],[]
    data=bytearray()
    def pc():
        return START+len(data)
    for n,_,lo,hi in list(f.sfc.event_ranges(native))[0x527:0x52d]:
        slot=f.slot(n)
        check(base[slot:slot+5]==bytes(5),'Changed slot')
        begin=pc()
        for line,(a,b)in SOURCES.items():
            left,right=0x3b0000+a,0x3b0000+b
            if not lo<=left<right<=hi:
                continue
            data.extend(base[lo:left])
            if line==65368:
                data.extend(h('4f40'))
            for i,page in enumerate(pages[line]):
                if i:
                    data.extend(h('4f40'))
                for j,row in enumerate(page):
                    if j:
                        data.append(0x24)
                    raw=h(f.batch.pack(row,14)['encoded'])
                    marks.extend(pc()+k.start()for k in re.finditer(rb'[\x50-\x5f]',raw))
                    data.extend(raw)
                if i+1<len(pages[line])or line in EXPLICIT:
                    pauses.append((line,pc()))
                    data.append(0x2c)
            if line==65356:
                data.append(0x24)
            lo=right
        data.extend(base[lo:hi])
        events[n]=(begin,pc())
        edits.append((slot,f.event_direct.SLOT.pack(begin&65535,0x4d,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'History too long')
    bitmap=bytearray((len(data)+7)//8)
    for mark in marks:
        bitmap[(mark-START)//8]|=1<<(mark%8)
    edits.extend([(START,bytes(data)),(table,bytes(bitmap))])
    return dict(marks=marks,events=events,pauses=pauses,edits=edits,pages=pages)


def build(base):
    return q.yew.join(base,base,event(base)['edits'])


def rebase(image):
    from . import redbud
    check(r.sha(image)==redbud.SHA,'Expected Redbud')
    base=parent()
    info=event(base)
    check(q.validate_layer(q.p.read(),image,info)==0xc3a3-0xb9d0,'Wrong household allocation')
    check(all(image[a:a+len(raw)]==base[a:a+len(raw)]for a,raw in info['edits']),
          'Changed household slots or marker bytes')
    fields=redbud.fields()
    check(set(info['events']).isdisjoint(n for layer in fields for n in layer['events']),'Slot overlap')
    trial=q.yew.join(image,base,info['edits'])
    check(len(redbud.verify_markers(trial,[*fields,info]))==1828,'Different marker count')
    return trial
