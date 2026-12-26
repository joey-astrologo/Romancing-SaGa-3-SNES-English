"""A Pidona artisan and Thomas’s guest room in the upper half of bank 75."""
from contextlib import closing
from functools import lru_cache
import json
import sqlite3
from . import cosmos as p, cress
from .remaster import check

r,n,h=p.r,p.n,p.h
f=n.a.f
FIRST,STOP=0x759828,0x75ada0
ROOT=r.WORK/'foxglove/craft'
PARENT='41cdf03683157697fc69aacebfa0dae85fcab21df3ceb0fd9f033715b38cf8bd'
SCRIPTS={
    0x521:(65054,65069,65157),0x522:(65183,),0x523:(65205,65207),
    0x524:(65228,),0x525:(65237,),0x526:(65259,)}
FIXED={
    65054:(('I used to hone my craft at',"the workshop in town. I can't",'imagine that place being',
            'around much longer, though.'),("Its masterpiece, the Matriarch's",'Spear, was stolen and the',
                                           'master craftsman was murdered.')),
    65157:(('Heh, imagine that!',),("The lad's done a lot of","growing up, hasn't he?"),
           ("All right! Let's give it another shot!",)),
    65183:(("I have to do something","for my grandfather.","@, I suggest you","take a look around town."),),
    65205:(('Add to party.',),),65207:(('Never mind.',),),65228:(('Well met,','@.'),)}
TOURS={2:('Please feel free to go out and see',"the city without me. I'll be sure",
          'to find you as soon as I am free.'),
       7:("I'm sure you'll find the city quite",'enjoyable, and we can meet up later.'),
       6:('@,','please feel free to explore','the city without me.')}
FORMAL={2:'Lord @,',7:'Lady @,',6:'@,'}
SHARED=('I have some business to attend',"to at my grandfather's behest.")


@lru_cache(maxsize=1)
def parent():
    b=p.n.read()
    data=p.q.yew.join(b,b,p.edits(b))
    check(r.sha(data)==PARENT,'Changed Cosmos reader')
    return data


def source(b):
    check(b[0x381166:0x381168]==h('2105')and b[0x3810cc:0x3810ce]==h('2205'),'Changed Pidona actors')
    check(b[0x3cd99e:0x3cd9b5]==h('33a9770b88655233a9467b2e33a933c02ec12e6e5e7d7b')
          and b[0x3cdbd8:0x3cdbef]==h('33a9470baf33a9224e037dc22e69c26933a9462e2ec55d'),'Wrong speech helpers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        messages=db.execute('select line,ja_cells,en_cells from messages where line between 65054 and 65259 order by line').fetchall()
    check([x[0]for x in messages]==[line for rows in SCRIPTS.values()for line in rows],'Changed messages')
    rev.update({'*member $00':h('3900'),'へ':h('9e'),'一':h('e5'),'親':h('216b'),'信':h('21fe'),'派':h('22b0')})
    jp={65054:b[0x3b61d8:0x3b6226]+b'\x2c',65069:b[0x3b622d:0x3b625c],65157:b[0x3b625e:0x3b628e],
        65183:b[0x3b62a8:0x3b62db]+b'\x2c',65205:b[0x3b62ed:0x3b62f4],65207:b[0x3b62f5:0x3b62f8],
        65228:b[0x3b631e:0x3b6324]+b'\x2c',65237:b[0x3b6324:0x3b632c],65259:b[0x3b632c:0x3b6368]}
    replies={}
    for line,j,e in messages:
        ja,en=json.loads(j),json.loads(e)
        for role,hero in zip(f.SPEAKERS,f.HEROES):
            if line in FIXED:
                if role:
                    continue
            elif line!=65069 and role not in FORMAL:
                continue
            def part(seq):
                return seq if line in FIXED else seq[seq.index('*'+hero)+1:seq.index('*end'+hero)]
            cells=part(ja)[:]
            if line==65183:
                check(cells.pop(1)=='*newline','Wrong implicit wrap')
            raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(cells))
            native=jp[line]
            if line==65069:
                native=native.replace(h('0b87'),h('6e5e7d7b'if role==7 else'65527b'if role>=4 else
                                                    '6552c0'if role==3 else'6552c1'))
                native=native.replace(h('0bae'),h('69c55d'if role==7 else'69'if role>=4 else
                                                    '69c2'if role==2 else'7dc2'))
            check(native==raw,f'Wrong Japanese {line} {hero}: {raw.hex()} vs {native.hex()}')
            words=''.join('@'if x=='*member $00'else x for x in part(en)).replace('*newline',' ')
            chunks=[' '.join(s.split())for s in words.split('*pause')if s.strip()]
            if line==65069:
                pages=replies[role]=(f.wrap(chunks[0],True),)
            elif line==65237:
                pages=((FORMAL[role],'well met.'),)
            elif line==65259:
                pages=(SHARED,TOURS[role])
            else:
                pages=FIXED[line]
            check(chunks==[' '.join(page)for page in pages],'Wrong Steam wording '+str(line))
    return replies


def event(b):
    check(r.sha(b)==PARENT,'Expected empty Cosmos reader')
    pages=source(b)
    marks,events,waits,pieces,edits=[],{},[],{},[]
    data=bytearray()
    def pc():
        return FIRST+len(data)
    def emit(line,rows,role=None):
        begin=len(marks)
        for i,row in enumerate(rows):
            if i:
                data.append(0x24)
            width=max(f.batch.width(row.replace('@',name))for name in (*cress.NAMES,'WWWWWWWW'))
            limit=8 if line==65228 else 14
            count=(width+15)//16
            check(0<count<=limit,'Long text '+row)
            if '@'in row:
                template=bytes(255 if x=='@'else 128+f.batch.CODES[x]for x in row)
                blocks=[bytes([0x50+i,0xff])+template for i in range(count)]
            else:
                blocks=n.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit)
            for block in blocks:
                marks.append(pc())
                data.extend(block)
        pieces.setdefault((line,role),[]).append((rows,marks[begin:]))
    def press(fresh=False):
        waits.append(pc())
        data.append(0x2c)
        if fresh:
            data.extend(h('4f40'))
    def voices(line,variants):
        for role,rows in variants.items():
            data.extend([0x33,0xa9,17*role,0x4e,2,0x4e,0])
            start=len(data)
            emit(line,rows,role)
            if line==65259 and role==6:
                data.extend(h("4e0150")*3)
            check(len(data)-start<256,'Too much text for one branch '+str(role)+' '+str(len(data)-start))
            data[start-1]=len(data)-start
    for script in SCRIPTS:
        start=pc()
        if script==0x521:
            emit(65054,FIXED[65054][0])
            press(True)
            emit(65054,FIXED[65054][1])
            data.extend(h('33c0002e2e'))
            press()
            data.append(0x28)
            voices(65069,{role:reply[0]for role,reply in pages.items()})
            press()
            data.append(0x29)
            for i,page in enumerate(FIXED[65157]):
                emit(65157,page)
                press(i<2)
            data.extend(h('35f788320a71'))
        elif script==0x522:
            data.extend(b[0x3b6294:0x3b62a8])
            emit(65183,FIXED[65183][0])
            # Match the native name dispatch, which consumes four ticks for
            # Julian and Khalid, three for Ellen and two for Sarah.
            data.extend(h('4e0150')*8+h('33a9034e024e064e01504e0150 33a9554e024e034e0150'))
            data.extend(h('363302'))
        elif script==0x523:
            data.extend(b[0x3b62de:0x3b62ed])
            emit(65205,FIXED[65205][0])
            data.extend(h('2426'))
            emit(65207,FIXED[65207][0])
            data.extend(b[0x3b62f8:0x3b630e])
        elif script==0x524:
            data.extend(b[0x3b630e:0x3b631e])
            emit(65228,FIXED[65228][0])
        elif script==0x525:
            voices(65237,{role:(title,'well met.')for role,title in FORMAL.items()})
        else:
            emit(65259,SHARED)
            press(True)
            voices(65259,TOURS)
            data.extend(h('363302'))
        slot=f.slot(script)
        check(b[slot:slot+5]==bytes(5),'Occupied selector')
        events[script]=(start,pc())
        edits.append((slot,f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP and (FIRST,STOP)in p.free(n.read()),'Occupied upper region')
    offset=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(b[offset:offset+len(bits)]==bytes(len(bits))and b[FIRST:pc()]==n.read()[FIRST:pc()],'Changed upper storage')
    edits.extend([(FIRST,bytes(data)),(offset,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,pauses=waits,pieces=pieces)


def build(b):
    return p.q.yew.join(b,b,event(b)['edits'])
