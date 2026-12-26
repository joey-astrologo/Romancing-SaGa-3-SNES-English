"""Compile Gon's rescue using the eight original A9 speaker settings."""
from contextlib import closing
import sqlite3
import json
from . import pidona_story as story, petunia, cartridge
from .remaster import check

f,h,r,p=story.f,story.h,story.r,petunia.a.p
ROOT=r.WORK/'anemone'
FIRST=0x4f8718
LINES={
    52726:("Where's Mitch gone?",'Have you seen her?'),
    52731:("She's all right.","She's at Lady Muse's",'house now.'),
    52739:('...',),
    52741:('I...I...','I was so scared!')}
ANSWERS=(
    ("It's okay, Gon.",'You were very brave.'),
    ("Don't be upset, Gon.",'What you did was','really brave.'),
    ('No need for that.', 'You did your duty, Gon.'),
    ('No good crying.', 'You were brave.', 'Be proud.'),
    ('Oh, sweetheart!',"Don't be upset.",'You were amazing!'),
    ("Don't cry.",'Ya did good.'),
    ('Gon, be strong.','You were brave.', 'No need to cry.'),
    ('There, there.', 'You were really', 'brave, Gon.'))
SOURCES={52726:(0x83e5,0x83f3),52731:(0x83f4,0x840d),52739:(0x8410,0x8412),
         52741:(0x8414,0x8421),52747:(0x8424,0x843a)}


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 52698 and 52747 order by line').fetchall()
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev['ぱ']=h('2267')
    def packed(seq):
        return b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(seq))
    check(r.sha(cart[0x3b8370:0x3b8449])=='1b143f2847dec0273d354b638bf18283f5a2acb84185d691ab665d939557e127'
          and [n for n,j,e in rows]==[52698,*SOURCES],'Changed rescue')
    native=list(f.sfc.event_ranges(cart))
    for n,raw in [(0xb7b,'33a9034e024e0355f82e33a9564e024e04517d602e5165602e'),
                  (0xba9,'33a9774e024e04c55c602ec28160'),(0xbaa,'33a9477b2e33a901752ec12e')]:
        _,_,a,b=native[n]
        check(cart[a:b]==h(raw),'Changed voice ending')
    for n,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        if n==52698:
            check(packed(ja)==cart[0x3b83a4:0x3b83bc],'Changed thanks')
            continue
        a,b=SOURCES[n]
        data=cart[0x3b0000+a:0x3b0000+b]
        if n!=52747:
            check(packed(ja)==data and ' '.join(LINES[n])==''.join(en).replace('*newline',' ').removesuffix('*pause'),
                  'Different speech '+str(n))
            continue
        for key,role in zip(f.HEROES,f.SPEAKERS):
            def chunks(seq):
                return seq[seq.index('*'+key)+1:seq.index('*end'+key)]
            # The three shared helpers change the pronoun, past tense and final particle.
            raw=data.replace(h('0b7b'),h('55f8'if role<4 else '517d60'if role in (5,6)else '516560'))
            raw=raw.replace(h('0ba9'),h('c55c60'if role==7 else'c28160'))
            raw=raw.replace(h('0baa'),h('7b'if role>=4 else'75'if role<=1 else'c1'))
            check(packed(chunks(ja)+['*pause'])==raw and
                  ' '.join(ANSWERS[role])==''.join(chunks(en)).replace('*newline',' '),'Wrong voice '+key)


def finish(base,event_id,start,data,marks,**metadata):
    slot=f.slot(event_id)
    check(base[slot:slot+5]==bytes(5),'Occupied script selector')
    end=start+len(data)
    bits=bytearray((len(data)+8)//8)
    for m in marks:
        bits[(m-start)//8]|=1<<(m%8)
    edits=[(slot,f.event_direct.SLOT.pack(start&65535,0x4f,end&65535)),(start,bytes(data)+b'\0'),
           (p.TABLE+(start-p.FIRST)//8,bytes(bits))]
    info=dict(events={event_id:(start,end)},edits=edits,marks=marks,**metadata)
    p.validate_layer(base,info)
    return info


def event(base):
    check(r.sha(base)==petunia.SHA,'Expected Petunia')
    source(base)
    data=bytearray()
    marks,pauses,paths=[],[],{}
    def pc():
        return FIRST+len(data)
    def emit(rows):
        for i,row in enumerate(rows):
            if i:
                data.append(0x24)
            count=(f.batch.width(row)+15)//16
            check(count<=8 and i<3,'Long line '+row)
            for part in cartridge.encode_blocks(row,count,f.batch.FONT,limit=8):
                marks.append(pc())
                data.extend(part)
    lo=0x83e4
    for n,(a,b)in SOURCES.items():
        data.extend(base[0x3b0000+lo:0x3b0000+a])
        if n==52747:
            for role,lines in enumerate(ANSWERS):
                data.extend([0x33,0xa9,role*17,0x4e,2,0x4e,0])
                begin,idx=len(data),len(marks)
                emit(lines)
                check(len(data)-begin<256,'Long role skip')
                data[begin-1]=len(data)-begin
                paths[role]=marks[idx:]
        else:
            emit(LINES[n])
        if n!=52739:
            pauses.append(pc())
            data.append(0x2c)
        lo=b
    data.extend(base[0x3b0000+lo:0x3b8449])
    return finish(base,0x57d,FIRST,data,marks,paths=paths,pauses=pauses)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


THANKS=(("Gon's safety has",'been ensured'),('thanks to your actions.',),('For that, I am','in your debt.'))


def gate(base):
    check(r.sha(base)==petunia.SHA,'Wrong palace parent')
    source(base)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        cells=json.loads(db.execute('select en_cells from messages where line=52698').fetchone()[0])
    check([x.strip()for x in ''.join(cells).replace('*newline','').split('*pause')]==
          [' '.join(page)for page in THANKS]+[''],'Changed Steam thanks')
    start=0x4f8a50
    data=bytearray(base[0x3b8370:0x3b83a4])
    marks,pauses=[],[]
    for i,page in enumerate(THANKS):
        if i:
            data.extend(h('4f40'))
        for j,row in enumerate(page):
            if j:
                data.append(0x24)
            count=(f.batch.width(row)+15)//16
            for part in cartridge.encode_blocks(row,count,f.batch.FONT,limit=8):
                marks.append(start+len(data))
                data.extend(part)
        pauses.append(start+len(data))
        data.append(0x2c)
    data.extend(base[0x3b83bc:0x3b83e4])
    return finish(base,0x57c,start,data,marks,pauses=pauses)


def joined(base):
    rescue,thanks=event(base),gate(base)
    together=dict(edits=rescue['edits']+thanks['edits'],marks=rescue['marks']+thanks['marks'],
                  events={**rescue['events'],**thanks['events']})
    p.validate_layer(base,together)
    return p.q.yew.join(base,base,together['edits'])


WARNING=('Wait—this is','the wrong way!')


def wrong_way(base):
    check(r.sha(base)==petunia.SHA,'Wrong warning parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        j,e=db.execute('select ja_cells,en_cells from messages where line=52828').fetchone()
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    ja=json.loads(j)
    raw=b''.join(rev[c]for c in f.sfc.symbols(ja[:-1]))
    check(ja[-1]=='*pause'and json.loads(e)==[' '.join(WARNING),'*pause']and
          base[0x3b8449:0x3b845d]==h('4b004d28')+raw+h('4800038050001720'),'Changed palace warning')
    start=0x4f8b40
    data=bytearray(base[0x3b8449:0x3b844d])
    marks=[]
    # Start the forced step on the original eighth command and draw the
    # remaining English blocks while the player walks back inside.
    for i,row in enumerate(WARNING):
        if i:
            data.append(0x24)
        count=(f.batch.width(row)+15)//16
        for part in cartridge.encode_blocks(row,count,f.batch.FONT,limit=8):
            marks.append(start+len(data))
            data.extend(part)
            if len(marks)==7:  # Seven draws and one newline.
                data.extend(base[0x3b8455:0x3b845d])
    check(len(marks)==10,'Unexpected warning width')
    return finish(base,0x57e,start,data,marks)


def layer(base):
    parts=event(base),gate(base),wrong_way(base)
    info=dict(edits=[edit for part in parts for edit in part['edits']],
              marks=[m for part in parts for m in part['marks']],
              events={n:v for part in parts for n,v in part['events'].items()})
    p.validate_layer(base,info)
    return info


def combined():
    base=petunia.read()
    return p.q.yew.join(base,base,layer(base)['edits'])


SHA='b23a108e345b3c130f002abeafced23eac9b0f2ffb73d6f896ba95a59c440be1'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Changed Anemone')
    return cart


def fields():
    return [*petunia.fields(),layer(petunia.read())]


IPS='d1c530d500c585e20e9706391381e48f7980353c7a4927b803afc22b3d6fd8ec'


def record():
    j=petunia.h.j
    t=read()
    j.fight.fight(FINAL/'outpost',t)
    print(j.fight.verify(FINAL/'outpost',t),flush=True)
    petunia.h.c.record_checks(FINAL,t)


def replay():
    j=petunia.h.j
    cart=read()
    petunia.a.primula_probe.record(FINAL,cart,petunia.a.s.event(petunia.a.s.parent()))
    j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)
    j.s.v.repair.a.record(FINAL/'repair',cart)
    petunia.h.door.run.capture_all(FINAL/'shadow',cart)
