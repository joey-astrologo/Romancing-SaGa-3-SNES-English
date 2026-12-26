"""Children in Old Town, Charl and the Dream Eater choice."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_order as o, verbena
from .remaster import check

q,f,h,r=o.q,o.f,o.h,o.r
ROOT=r.WORK/'pidona-story'
PARENT=verbena.SHA
GROUPS={(0x4dc558,0x4dd358):tuple(range(0x557,0x560)),
        (0x4dd6b8,0x4ddbd0):(0x562,0x563,0x564)}
SOURCES={66993:(0x77ca,0x77e7),67002:(0x77ed,0x77ff),67011:(0x7805,0x7816),
         67017:(0x7817,0x7829),67023:(0x782a,0x783b),67029:(0x783c,0x784c),
         67042:(0x785c,0x7870),67051:(0x7870,0x7897),67058:(0x7898,0x78ba),
         67117:(0x78bd,0x7943),67143:(0x794c,0x7957),67153:(0x795e,0x7965),
         67155:(0x7966,0x796d),67157:(0x796e,0x7976),67165:(0x7980,0x799b),
         67223:(0x799c,0x79ba),67228:(0x79bb,0x79cc),67464:(0x7c68,0x7c8d),
         67502:(0x7cc8,0x7ced),67532:(0x7d19,0x7d21)}
VOICES=(67058,67165,67228)
MENU=(67153,67155,67157)
WIDE=(66993,67051,67117,67143,67464,67502,67532)
PREP=(67464,67502)


def source(cart):
    check(r.sha(cart[0x3b77c5:0x3b79de])=='b12c7189866786e5303db03eab8b935cfad8deb6683e818c838c3c05941faba4'and
          r.sha(cart[0x3b7c65:0x3b7d86])=='2b9dc95ac005ba03816b5de830251777354a5cc0d9194df1f7783a3270815cf8'and
          r.sha(cart[0x3cdbef:0x3cdf6f])=='bf9e97cbe4c043f901bf6103bba1ba51659999f937c6410e0772d32da0c26b0a',
          'Changed Dream Eater source or Japanese speech helpers')
    pages,voices={},{}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=[]
        for lo,hi,sha in [(66993,67228,'e06dc3f8724d2311b94b698bf10bbc116073d3c850a3a5529eed65cce6ab5ea1'),
                          (67464,67532,'55cba237676dab6b6397465218aaaeb2dacfc6224ebe92477ea90907747a82a4')]:
            data=db.execute('select line,ja_cells,en_cells from messages where line between ? and ? order by line',(lo,hi)).fetchall()
            check(r.sha(json.dumps(data,separators=(',',':')).encode())==sha,'Different Steam messages')
            rows+=data
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    rev.update({'へ':h('9e'),'一':h('e5'),'飲':h('22c1'),'選':h('2243'),'識':h('237a')})
    def voice(cells,key):
        return cells[cells.index('*'+key)+1:cells.index('*end'+key)]
    for line,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        def layout(blocks):
            text=''.join(blocks).replace('*newline',' ')
            if line in PREP:
                text=text.replace("people. Well","people.*pauseWell")
            return tuple(f.wrap(t.strip(),line in WIDE)for t in text.split('*pause')if t.strip())
        if line in VOICES:
            for hero,role in zip(f.HEROES,f.SPEAKERS):
                tag='female'if line==67228 and role>=4 else hero
                voices[line,role]=layout(voice(en,tag))
            ja=voice(ja,'julian')+['*pause']
        else:
            pages[line]=layout(en)
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(ja))
        # The original script uses common gender and individual ending calls.
        if line==67058:
            raw=raw.replace(h('be7e'),h('0bb0')).replace(h('6552c55d56'),h('0be8')).replace(h('7dc55d56'),h('0bea0beb'))
        elif line==67165:
            raw=raw.replace(h('c55d68'),h('0bec')).replace(h('86ab'),h('0b76')).replace(h('ee576e5d'),h('0be5'))
        elif line==67228:
            raw=raw.replace(h('526e5d'),h('0bed'))
        elif line in (67042,67143):
            raw=raw[:-1]
        a,b=SOURCES[line]
        check(cart[0x3b0000+a:0x3b0000+b].replace(b'$',b'')==raw.replace(b'$',b''),'JP mismatch '+str(line))
    return pages,voices


def event(base):
    check(r.sha(base)==PARENT,'Expected Verbena')
    pages,voices=source(base)
    original=r.rom_bytes()
    native=list(f.sfc.event_ranges(original))
    available=q.free(q.p.read())
    edits,marks,pauses,events,paths=[],[],[],{},{}
    def pc():
        return start+len(data)
    def pause():
        pauses.append((line,pc()))
        data.append(0x2c)
    def say(blocks):
        for i,page in enumerate(blocks):
            if i:
                data.extend(h('4f40'))
            for j,row in enumerate(page):
                if j:
                    data.append(0x24)
                raw=h(f.batch.pack(row,14)['encoded'])
                marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                data.extend(raw)
            if i+1<len(blocks):
                pause()
    for (start,stop),ids in GROUPS.items():
        check((start,stop)in available and base[start:stop]==original[start-0x400000:stop-0x400000],
              'Occupied story range')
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
                if line in (67143,67228):
                    data.extend(h('4f40'))
                if line in VOICES:
                    for low in range(5 if line==67228 else 8):
                        high=7 if line==67228 and low==4 else low
                        data.extend([0x33,0xa9,low*16+high,0x4e,2,0x4e,0])
                        here,at=len(data),len(marks)
                        say(voices[line,low])
                        check(0<len(data)-here<256,'Long reply')
                        data[here-1]=len(data)-here
                        for role in range(low,high+1):
                            check(voices[line,role]==voices[line,low],'Different voices')
                            paths[line,role]=marks[at:]
                    pause()
                else:
                    say(pages[line])
                    if line in (67051,67117,67223,67464,67502,67532):
                        pause()
                    if line in MENU[:-1]:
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
    info=dict(marks=marks,events=events,pauses=pauses,edits=edits,paths=paths,pages=pages,voices=voices)
    q.validate_layer(q.p.read(),base,info)
    return info


def build(base):
    return q.yew.join(base,base,event(base)['edits'])
