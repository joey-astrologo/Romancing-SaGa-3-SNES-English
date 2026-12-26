"""Katarina considers hiding her equipment, events 404 and 409 through 40C."""
from contextlib import closing
import json
import re
import sqlite3
from . import yew,clover_check as prior
from .remaster import check

c=prior.c
r,h,s,p=c.r,c.h,c.s,c.p
ROOT=r.WORK/'poppy-gear'
PARENT=prior.SHA
NATIVE={0x404:(0x3b0916,0x3b092f),0x409:(0x3b095f,0x3b0987),0x40a:(0x3b0987,0x3b09c4),
        0x40b:(0x3b09c4,0x3b0a06),0x40c:(0x3b0a06,0x3b0a35)}
# Only replace the specified text spans. Each menu and both transfers use the original commands.
PAGES={
    62436:(0x091a,0x092c,(("Here won't work. This jar is","already full of crisp pickles."),)),
    62479:(0x0963,0x0984,(("This looks like it would be a","good place to hide my things."),
                         ("But I'd definitely be spotted by someone.",))),
    62500:(0x0995,0x09c3,(("They're not going to leave me","armed if they arrest me."),
                         ("I wonder if I could stash","my gear somewhere."))),
    62520:(0x09d4,0x09e5,(("This looks like an ideal spot.",),)),
    62527:(0x09ec,0x09f4,(("Hide items.",),)),
    62529:(0x09f6,0x09fb,(("Keep items.",),)),
    62545:(0x0a08,0x0a11,(("Looks like it's all here.",),)),
    62548:(0x0a14,0x0a1e,(("Retrieve items.",),)),
    62550:(0x0a20,0x0a27,(("Leave items.",),)),
}
RECORDS=list(PAGES)
AREAS=((0x53ad00,0x53ae40,'62d2fd6313984e735fb919d0ad3b02e1b8ee267d9959e6b311ae595700b6299f'),
       (0x53ae48,0x53b0f8,'d9d06539ec7539a7dd5081e2ef66d8da3cf61100e8ead73d345eeaa34c297c94'))


def parent():
    base=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Clover')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 62436 and 62550 order by line').fetchall()
        rev=s.c.t.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev.update({'ぱ':h('2267'),'隠':h('214e')})
    check([v[0]for v in rows]==RECORDS,'Missing gear dialogue')
    for n,j,e in rows:
        a,b,pages=PAGES[n]
        raw=b''.join(s.c.t.sfc.control(k)or rev[k]for k in s.c.t.sfc.symbols(json.loads(j)))
        if n==62436:
            # Steam marks the break explicitly after ten Japanese glyphs.
            check(raw[10:11]==h('24'),'Wrong jar break')
            raw=raw[:10]+raw[11:]
        words=''.join(json.loads(e)).replace('*newline',' ')
        check(base[0x3b0000+a:0x3b0000+b]==raw.rstrip(h('2c24')) and
              [v.strip()for v in words.split('*pause')if v.strip()]==[' '.join(lines)for lines in pages],
              'Different gear text '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(all(r.sha(base[a:b])==sha for a,b,sha in c.READERS[1:])and
          r.sha(base[p.TABLE:p.TABLE+0x2ec])=='a661e45d842487dfa518e5891b4e20f4117eeb257214f8c8f2f0d2a45ec22813',
          'Changed text reader')
    check(base[0x3b090a:0x3b0a35]==stock[0x3b090a:0x3b0a35],'Changed gear script')
    for lo,hi,sha in AREAS:
        check(r.sha(base[lo:hi])==sha and
              base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000],
              'Occupied gear area')
        check(not any(base[p.TABLE+(lo-p.LOW)//8:p.TABLE+(hi-p.LOW)//8]),'Occupied gear marker')
    for k in range(0x403,0x40d):
        at=s.c.t.c.home.slot(k)
        check(base[at:at+5]==bytes(5),'Occupied gear event')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        check(all(not lo<=int.from_bytes(match[1],'little')<hi for lo,hi,_ in AREAS),'Occupied gear reference')
    for n in range(3072):
        a,bank,z=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check(all((bank<<16|z)<lo or (bank<<16|a)>=hi for lo,hi,_ in AREAS),'Event overlap')


def event(base):
    guard(base)
    source(base)
    origin,stop,_=AREAS[0]
    data=bytearray()
    bits=bytearray((stop-origin)//8)
    edits,events,marks,spans=[],{},[],{}
    def pc():
        return origin+len(data)
    def draw(line):
        count=(s.a.batch.width(line)+15)//16
        for j,block in enumerate(s.a.cartridge.encode_blocks(line,count,s.a.batch.FONT,limit=limit)):
            if k==0x404 and line==PAGES[62436][2][0][-1] and j==count-3:
                # The original flag write occurs three ticks before the last English tile.
                data.extend(base[0x3b092c:0x3b092f])
            check(pc()+len(block)<stop,'Gear text overflow')
            marks.append(pc())
            bits[len(data)//8]|=1<<(len(data)%8)
            data.extend(block)
    def finish():
        edits.extend([(origin,bytes(data)),(p.TABLE+(origin-p.LOW)//8,bytes(bits))])
    for k,(lo,hi)in NATIVE.items():
        if k==0x40a:
            finish()
            origin,stop,_=AREAS[1]
            data=bytearray()
            bits=bytearray((stop-origin)//8)
        start=pc()
        limit=9 if k==0x40c else 14
        off=lo
        if k==0x40a:
            data.extend(base[off:0x3b098c])
            data.extend(h('4f1d'))
            off=0x3b098d
        for n,(a,b,pages)in PAGES.items():
            if not lo<=0x3b0000+a<hi:
                continue
            if n==62527:
                # The first visit scrolls two frames longer in Japanese. Use
                # the same "already explained" test as 40A before the wait.
                pause=base[off:0x3b09e7]
                check(pause==h('2c24'),'Different gear pause')
                skip=h('4e0150')
                repeat=skip*3+pause
                initial=skip*6+pause+skip+bytes([0x4e,len(repeat)])
                data.extend(base[0x3b0990:0x3b0993]+bytes([0x4e,len(initial)])+initial+repeat)
                off=0x3b09e7
            data.extend(base[off:0x3b0000+a])
            if n in (62436,62479,62520):
                data.extend(h('4f40'))
            first=pc()
            for i,lines in enumerate(pages):
                if i:
                    data.extend(h('2c24'))
                for j,line in enumerate(lines):
                    if j:
                        data.append(0x24)
                    draw(line)
            spans[n]=(first,pc())
            off=0x3b0000+b
        if k!=0x404:
            # Match the final flag or the first frame of the selection loop.
            data.extend(h('4e0150')*{0x409:6,0x40b:5,0x40c:5}.get(k,0))
            data.extend(base[off:hi])
        check(pc()<stop,'Gear script overflow')
        events[k]=(start,pc())
        edits.append((s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start%65536,0x53,pc()%65536)))
        data.append(0)
    finish()
    return dict(edits=edits,events=events,marks=marks,spans=spans)


def build(base):
    return yew.join(base,base,event(base)['edits'])
