"""Ellen and Sarah weigh the decision to leave Loanne together."""
from contextlib import closing
import json
import re
import sqlite3
from . import crocus, primula, freesia as f
from .remaster import check

r,h=crocus.r,primula.h
ROOT=r.WORK/'crocus-sisters'
FIRST,STOP=0x4f83c8,0x4f8f00
PARENT='82a3aa4a99f16e068cf618e7a82d44f353ab9d91dab9f3ba9fb7f322d7391b82'
SOURCES={49674:(0x2a16,0x2a3d),49686:(0x2a42,0x2a4c),49688:(0x2a4d,0x2a59),
         49695:(0x2a60,0x2a92),49705:(0x2a93,0x2ab6),49719:(0x2ab9,0x2ac9),
         49745:(0x2ae1,0x2aff),49750:(0x2b00,0x2b26)}
PAGES={
    49674:(("What's goin'",'through your head?'),("You're still a child! You","can't just wander off."),("We're going home!",)),
    49686:(("I'm not a child!",),),49688:(('Come with me!',),),
    49695:(("I know it'll be hard,",'but I also know'),("there's a whole world",'out there to see.'),
           ("So please...you're",'my sister.')),
    49705:(("I guess there's no way",'around it, eh,','Sarah?'),("Fine, I'll go with ya.",)),
    49719:(('Thank you, Sis!',),),
    49745:(("I don't have to bend",'to your every whim.'),),
    49750:(("You're impossible!",),('Fine. Do whatever','you want.'))}


def parent():
    return primula.install(crocus.read())


def source(base):
    check(r.sha(base[0x3b29ee:0x3b2b35])=='115601a8a8b816159ac7507f0fab8c77b1c038736e5da30e3fb8ddb6f0f1dae6',
          'Wrong pub scripts')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 49674 and 49750 order by line').fetchall()
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    rev.update({'へ':h('9e'),'一':h('e5'),'*member $00':h('3900')})
    check([n for n,j,e in rows]==list(PAGES),'Missing sister lines')
    for n,j,e in rows:
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(json.loads(j)))
        lo,hi=SOURCES[n]
        check(base[0x3b0000+lo:0x3b0000+hi]==raw,'Japanese mismatch '+str(n))
        en=''.join(json.loads(e)).replace('*pause',' ').replace('*newline',' ').replace('*member $00','Sarah')
        check(' '.join(en.split())==' '.join(row for page in PAGES[n]for row in page),'English mismatch '+str(n))


def event(base):
    check(r.sha(base)==PARENT,'Expected Crocus with Primula reader')
    source(base)
    native=list(f.sfc.event_ranges(r.rom_bytes()))
    data=bytearray()
    edits,events,pauses,marks=[],{},[],[]
    def pc():
        return FIRST+len(data)
    def line(text):
        check(f.batch.width(text)<=128,'Line overflow')
        blob=h(f.batch.pack(text,8)['encoded'])
        marks.extend(pc()+match.start()for match in re.finditer(rb'[\x50-\x5f]',blob))
        data.extend(blob)
    for n in (0x47c,0x47e):
        slot=f.slot(n)
        check(base[slot:slot+5]==bytes(5),'Nonempty slot')
        _,_,lo,hi=native[n]
        start=pc()
        for k,(a,b)in SOURCES.items():
            left,right=0x3b0000+a,0x3b0000+b
            if not lo<=left<right<=hi:
                continue
            data.extend(base[lo:left])
            for i,page in enumerate(PAGES[k]):
                if i:
                    data.extend(h('4f40'))
                for j,row in enumerate(page):
                    if j:
                        data.append(0x24)
                    if row!='Sarah?':
                        line(row)
                        continue
                    name=pc()
                    data.extend(h('4f5c020000'))
                    line(row)
                    data.extend(h('4e00'))
                    branch=len(data)
                    data[name-FIRST+3:name-FIRST+5]=bytes([pc()-name-5])*2
                    for index in range((f.batch.width('WWWWWWWW?')+15)//16):
                        marks.append(pc())
                        data.extend(bytes([0x50+index,255,254,128+f.batch.CODES['?']]))
                    data[branch-1]=len(data)-branch
                if k==49686:
                    data.append(0x24)
                elif k!=49688:
                    pauses.append((k,pc()))
                    data.append(0x2c)
            lo=right
        data.extend(base[lo:hi])
        events[n]=(start,pc())
        edits.append((slot,f.event_direct.SLOT.pack(start&65535,0x4f,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'No room for sisters')
    bits=bytearray((len(data)+7)//8)
    for pos in marks:
        bits[(pos-FIRST)//8]|=1<<(pos%8)
    edits.extend([(FIRST,bytes(data)),(primula.TABLE+(FIRST-primula.FIRST)//8,bytes(bits))])
    info=dict(marks=marks,events=events,pauses=pauses,edits=edits,pages=PAGES,name=name)
    primula.validate_layer(base,info)
    return info


def plain(base):
    return primula.q.yew.join(base,base,event(base)['edits'])


def build(base):
    from . import primula_names
    info=event(base)
    cart=primula.q.yew.join(base,base,info['edits'])
    return primula_names.install(cart,info['name'],info['events'][0x47c][1])
