"""Khalid visits Sarah first in the Loanne pub. Two Cosmos entries on Flax."""
from contextlib import closing
import sqlite3
import json
from . import flax as b,cartridge
from .remaster import check

f,p,h,r=b.a.f,b.c,b.a.h,b.r
ROOT=r.WORK/'larkspur-lance'
FIRST,STOP=0x75ba40,0x75be30
PAGES={
  50179:(('Sarah,',"I'll be heading off to",'Lance soon.'),),
  50190:(('@,','I suppose this is','goodbye.'),),
  50197:(('Wanna come along?',),),50199:(('Take care.',),),
  50205:(('And you as well,','@.'),),
  50212:(('I can picture the','sour lemon look on',"my sister's face..."),),
  50221:(('Lance, huh?',),),
  50225:(("That's where the",'Matriarch Mausoleum is.'),("Maybe it's worth",'a visit.')),
  50238:(('Definitely!',),("I've always wanted",'to visit the hometown','of the Matriarch!'))}
SCRIPTS={0x485:(50179,50190,50197,50199,50205),0x486:(50212,50221,50225,50238)}
PREFIX={50179:'4d28',50190:'29',50197:'282526',50199:'26',50205:'312a2a2f0486',
        50212:'',50221:'2a41000203172f4b0429',50225:'41000302172f',50238:'2a4b0329'}
RETURN='2a480003023c01172040000317204000010b39400002320b39'
END={0x485:'',0x486:RETURN}


def source(base):
    check(base[0x3b2d4e:0x3b2d64]==h('3330cc04833333cc04843334cc04853331cc04872e2e')and
          base[0x382df3:0x382df5]==h('8204'),'Wrong Sarah approach')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rows=list(db.execute('select line,ja_cells,en_cells from messages where line between 50179 and 50238 order by line'))
        for category,slot,expected in [('places',14,'Lance'),('places',60,'Matriarch Mausoleum'),
                                       ('characters',2,'Sarah'),('characters',4,'Khalid')]:
            at,raw,name=db.execute('select offset,raw,unity_en from slots where category=? and slot=?',(category,slot)).fetchone()
            check(name==expected and raw==base[at:at+len(raw)],'Wrong Lance source')
    check([n for n,j,e in rows]==list(PAGES),'Missing Lance lines')
    rev.update({'へ':h('9e'),'*member $00':h('3900'),'*place $0e':h('3b0e'),'*place $3C':h('3b3c')})
    tokens={'*place $0e':'Lance','*place $3C':'Matriarch Mausoleum','*NPCname $02':'Sarah','*member $00':'@'}
    ja={}
    for n,j,e in rows:
        ja[n]=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols([g for g in json.loads(j)if not g.startswith(';')]))
        en=''.join(tokens.get(x,x)for x in json.loads(e)).replace('*newline',' ')
        check([' '.join(q.split())for q in en.split('*pause')if q.strip()]==[' '.join(page)for page in PAGES[n]],
              f'Changed Steam {n}')
        check(en.count('*pause')=={50179:1,50190:1,50212:1,50225:3,50238:2}.get(n,0),'Different Steam advance')
    for n,_,lo,end in f.sfc.event_ranges(r.rom_bytes()):
        if n in SCRIPTS:
            raw=b''.join(h(PREFIX[i])+ja[i]for i in SCRIPTS[n])+h(END[n])
            check(base[lo:end]==raw,'Different Japanese '+hex(n))


def event(base):
    check(r.sha(base)==b.SHA,'Wrong Lance parent')
    source(base)
    check((FIRST,STOP)in p.free(b.n.read())and
          base[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],'Occupied Lance gap')
    data=bytearray()
    marks,edits,events,waits,paths=[],[],{},{},{}
    def pc():
        return FIRST+len(data)
    for n,lines in SCRIPTS.items():
        start=pc()
        check(base[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied Lance slot')
        for i in lines:
            paths[i]=[]
            data.extend(h('284f402526'if i==50197 else PREFIX[i]))
            if i==50225:
                waits[50221,0]=pc()
                data.extend(h('2c4f40'))
            for page,rows in enumerate(PAGES[i]):
                if page:
                    data.extend(h('4f40'))
                for row,text in enumerate(rows):
                    if row:
                        data.append(0x24)
                    count=(f.batch.width(text.replace('@','WWWWWWWW'))+15)//16
                    check(1<=count<=8,'Lance overflow')
                    if '@'in text:
                        template=bytes(255 if c=='@'else 128+f.batch.CODES[c]for c in text)
                        blocks=[bytes([0x50+k,255])+template for k in range(count)]
                    else:
                        blocks=cartridge.encode_blocks(text,count,f.batch.FONT,limit=8)
                    for block in blocks:
                        paths[i].append(pc())
                        marks.append(pc())
                        data.extend(block)
                # Match the original first wait and the choice activation.
                data.extend(h('4e0150')*{50179:11,50199:1}.get(i,0))
                if i in (50179,50190,50212,50225,50238):
                    waits[i,page]=pc()
                    data.append(0x2c)
                elif i in (50197,50221):
                    data.append(0x24)
                else:
                    waits[i,page]=pc()
        data.extend(h(END[n]))
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Lance script size')
    offset=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(base[offset:offset+len(bits)]==bytes(len(bits)),'Occupied Lance markers')
    edits.extend([(FIRST,bytes(data)),(offset,bytes(bits))])
    return dict(events=events,marks=marks,paths=paths,waits=waits,edits=edits)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='f52272163a9c0790e555fa4b6142df284c2d6bd295d974fed9d4538e5460109f'
FINAL=ROOT/SHA[:8]
