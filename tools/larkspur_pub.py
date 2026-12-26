"""Five controller-reachable Loanne pub events, incremental Cosmos overlay on Flax."""
import json
import sqlite3
from contextlib import closing
from . import flax as b, myules_pub
from .remaster import check

f,r,h,p=b.a.f,b.r,b.a.h,b.c
ROOT=r.WORK/'larkspur-pub'
FIRST,STOP=0x75af50,0x75b840
PLACES={0:'Pidona',14:'Lance',55:'Archfiend Palace',60:'Matriarch Mausoleum'}
PAGES={
  50781:(('Have you seen the Archfiend Palace?', 'It still stands on','the outskirts of Pidona.'),),
  50794:(('Lance is famous for the','Matriarch Mausoleum.'),),
  50807:(('The Matriarch what?',),),
  50810:(('Mausoleum. You know!',),('A burial chamber for','the deceased.')),
  50817:(('Oh, you mean a tomb.',),),
  50820:(("That's a disrespectful","way to put it."),),
  50822:(('Go see for yourself.',),),
  50829:(('If you want to recruit an ally,','part ways with an ally,','or get information,','try visiting the local pub.'),),
  50842:(('But remember, no liquor for the kids!',),),
  50851:(('Welcome to the','Brewing Loanne.'),),
  50854:(('Anything new?',),),50856:(('Part with ally.',),),50858:(('Banter.',),),
  50873:(('Myules is the','largest port town','in the region.'),)}
LINES={0x497:(50781,),0x498:(50794,50807,50810,50817,50820,50822),0x499:(50829,50842),
       0x49a:(50851,50854,50856,50858),0x49b:(50873,)}
PRE={50794:'4d',50807:'3330cc4e022e2e2c28',50810:'2c29',50817:'2c28',50820:'2c29',50822:'2b08',
     50829:'34d9020ad8',50842:'3332cc4e022e2e2c24',50851:'4b014d',50854:'282526',50856:'2426',50858:'2426'}
TAIL={0x49a:'272a2a2f049b049c4f4f0b33290b34',0x49b:'351682'}


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'建':h('234b'),'墓':h('23a5')})
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 50781 and 50873 order by line').fetchall()
        for idx,name in PLACES.items():
            at,raw,english=db.execute("select offset,raw,unity_en from slots where category='places' and slot=?",(idx,)).fetchone()
            check(at==0x3d1dc0+10*idx and raw==cart[at:at+10] and name==english,'Changed town slot')
    check([i for i,j,e in rows]==list(PAGES),'Changed Loanne pub lines')
    ja={}
    places={f'*place ${k:02X}':v for k,v in PLACES.items()}
    for line,j,e in rows:
        cells=[t for t in json.loads(j)if not t.startswith(';')]
        ja[line]=b''.join(bytes([0x3b,int(x[-2:],16)])if x in places else f.sfc.control(x)or rev[x]
                          for x in f.sfc.symbols(cells)).strip(b'\x24\x2c')
        en=''.join(places.get(t,t)for t in json.loads(e)).replace('*newline',' ')
        check(tuple(x.strip()for x in en.split('*pause')if x.strip())==tuple(' '.join(y)for y in PAGES[line]),
              f'Wrong Steam text {line}')
    check(cart[0x3b357d:0x3b35a6]==myules_pub.source()[0]and
          r.sha(cart[0x382de0:0x382e43])=='a36540c1928b3935d2d560cc6e7f7de38ce5c6e64bd406c474004a5b455982a7',
          'Wrong Loanne speakers')
    for n,_,lo,end in f.sfc.event_ranges(r.rom_bytes()):
        if n in LINES:
            expected=b''.join(h(PRE.get(i,''))+ja[i]for i in LINES[n])+h(TAIL.get(n,''))
            check(cart[lo:end]==expected,f'Wrong Japanese {n:X}')


def event(cart):
    check(r.sha(cart)==b.SHA,'Expected Flax')
    source(cart)
    check((0x75af48,STOP)in p.free(b.n.read())and
          cart[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],'Occupied Cosmos gap')
    marks,edits,events,paths=[],[],{},{}
    data=bytearray()
    def pc():
        return FIRST+len(data)
    for n,lines in LINES.items():
        start=pc()
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Already relocated')
        for k in lines:
            paths[k]=[]
            prefix=h(PRE.get(k,''))
            if k==50820:
                prefix+=h('4f40')
            if k==50822:
                prefix+=b'\x24' # Finish the timed sentence on a fresh line.
            if k==50842:
                prefix=prefix[:-1]+h('4f40')
            data.extend(prefix)
            for page,rows in enumerate(PAGES[k]):
                if page:
                    data.extend(h('2c4f40'))
                for row,text in enumerate(rows):
                    if row:
                        data.append(0x24)
                    limit=13 if n in (0x497,0x499)else 8
                    count=(f.batch.width(text)+15)//16
                    check(0<count<=limit,f'Pub line overflow {text}')
                    for col,block in enumerate(b.n.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=limit)):
                        # The longer clue has three more draw steps. The original
                        # map grant remains on step 16, before the last three.
                        if k==50873 and row==2 and col==count-3:
                            data.extend(h(TAIL[n]))
                        paths[k].append(pc())
                        marks.append(pc())
                        data.extend(block)
            # One native skip takes one dispatch. Keep each original short
            # line's exit or page trigger at the native frame.
            data.extend(h('4e0150')*{50781:6,50794:3,50807:1,50817:1,50829:8,50842:8}.get(k,0))
        if n==0x49a:
            # Menu selection starts on the same frame as the Japanese script.
            data.extend(h('4e0150')*2+h(TAIL[n]))
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Pub region full')
    offset=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[offset:offset+len(bits)]==bytes(len(bits)),'Occupied marker range')
    edits.extend([(FIRST,bytes(data)),(offset,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,paths=paths)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])


SHA='6508997b4f2f576f8905f87aa0a26b91d7f6bdd58bbb598a9df5ae32a5433cb8'
FINAL=ROOT/SHA[:8]
