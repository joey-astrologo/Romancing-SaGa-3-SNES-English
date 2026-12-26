"""Thomas asks Sarah about Pidona. A separate Cosmos script over Flax."""
from contextlib import closing
import sqlite3
import json
from . import flax as b,cartridge
from .remaster import check

r,f,p,h=b.r,b.a.f,b.c,b.a.h
ROOT=r.WORK/'larkspur-table'
FIRST,STOP=0x75c2a0,0x75cfb8
ID=0x484
# The original inclusive start, exclusive limit, Steam range and English pages.
GROUPS=(
 (0x2da9,0x2dbe,50016,[("Sarah, I'll soon be","making my way to","Pidona.")]),
 (0x2dbf,0x2dcd,50028,[('That sounds so','exciting! Could I come','along to Pidona, too?')]),
 (0x2dd7,0x2df0,50040,[("You'll only get in","@'s way","if ya do.")]),
 (0x2dfb,0x2e2f,50053,[("That's not true,","and you know it!"),("Why do you insist on","babying me so much?"),
                         ("I'm no longer a child.","I wish to see the world!")]),
 (0x2e33,0x2e6b,50073,[("Well, if that's the","attitude you're going","to take..."),
                        ("Fine. Go to Pidona","or wherever else","you like."),("But if you","run back crying,",),
                        ("I'll just cross my","arms and say",'"I told you so"!')]),
 (0x2e73,0x2e78,50100,[('Hmph!',)]),
 (0x2e8f,0x2e9c,50111,[("I'm sorry you had to","witness that,","@...")]),
 (0x2e9d,0x2ec9,50117,[('My word.',),("I can't recall ever","having seen you two","fight like that."),
                        ("And that wasn't","really about you","leaving, was it?")]),
 (0x2eca,0x2ef5,50128,[("I wish I knew. I just...","want to see more","of the world, you know?"),
                        ("I mean, I always","wanted to see Pidona.","But she got so angry..."),('And then she...',)]),
 (0x2ef6,0x2f1e,50146,[('Yeah, she certainly','was beyond frustrated.'),("I'll talk to her.",),
                        ("I know she's being","overprotective,"),("but she's a","reasonable woman."),
                        ("I know she'll","come around.")]),
 (0x2f1f,0x2f2b,50160,[('Thank you so much,','@...')]))
# Six emphatic delays and four long hesitations. Pages are numbered within each group.
HOLDS={(50073,0,0):8,(50073,0,1):8,(50073,1,0):8,(50073,2,0):8,(50073,3,0):8,(50073,3,1):8,
       (50128,0,0):32,(50128,0,1):32,(50128,0,2):32,(50128,1,1):32}
ACTIVE=tuple(i for _,_,i,_ in GROUPS)
NATIVE=(0,1,2,3,4,5,6,9,10,11,12,13,14,16,17,21,22)


def source(base):
    check(base[0x3b2d4e:0x3b2d64]==h('3330cc04833333cc04843334cc04853331cc04872e2e')and
          base[0x382df3:0x382df5]==h('8204'),'Wrong Sarah route')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rows=list(db.execute('select line,ja_cells,en_cells from messages where line between 50016 and 50160 order by line'))
        for category,slot,expected in [('places',0,'Pidona'),('characters',2,'Sarah'),('characters',3,'Thomas')]:
            at,raw,name=db.execute('select offset,raw,unity_en from slots where category=? and slot=?',(category,slot)).fetchone()
            check(name==expected and raw==base[at:at+len(raw)],'Wrong pub name')
    rev.update({'へ':h('9e'),'一':h('e5'),'*member $00':h('3900'),'*place $00':h('3b00')})
    tokens={'*place $00':'Pidona','*NPCname $02':'Sarah','*member $00':'@'}
    for (a,e,line,pages),stop in zip(GROUPS,(*ACTIVE[1:],50161)):
        ja=bytearray()
        en=''
        for k,j,v in rows:
            if line<=k<stop:
                ja.extend(b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([x for x in json.loads(j)if not x.startswith(';')])))
                en+=''.join(tokens.get(x,x)for x in json.loads(v))
        raw=base[0x3b0000+a:0x3b0000+e]
        for op,count in [(h('2b08'),6 if line==50073 else 0),(h('2b20'),4 if line==50128 else 0)]:
            check(raw.count(op)==count,'Missing native pause')
            raw=raw.replace(op,b'')
        if line==50053:
            ja=ja.replace(h('2c24c281'),h('2c24efc281')) # SFC 私だって
        check(raw==ja,f'Wrong Thomas dialogue {line}: {raw.hex()} vs {ja.hex()}')
        pauses=en.count('*pause')
        expected=[' '.join(page)for page in pages]
        if line==50128:
            # One Steam sentence with two native timed panels.
            expected=[' '.join(expected[:2]),*expected[2:]]
        chunks=[' '.join(text.replace('*newline',' ').split())for text in en.split('*pause')if text.replace('*newline',' ').strip()]
        check(pauses==len(expected)and chunks==expected,f'Wrong English {line}')
    return tuple(n for n,j,v in rows)


def event(base):
    check(r.sha(base)==b.SHA and base[f.slot(ID):f.slot(ID)+5]==bytes(5),'Wrong Thomas parent or slot')
    lines=source(base)
    check((FIRST,STOP)in p.free(b.n.read()) and
          base[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],'Occupied Thomas gap')
    marks,waits,holds=[],[],[]
    payload=bytearray()
    def pc():
        return FIRST+len(payload)
    prev=0x2da7
    for lo,hi,line,pages in GROUPS:
        payload.extend(base[0x3b0000+prev:0x3b0000+lo])
        prev=hi
        for i,page in enumerate(pages):
            if i or line in (50100,50117,50128,50146,50160):
                payload.extend(h('4f40'))
            for y,text in enumerate(page):
                if y:
                    payload.append(0x24)
                count=(f.batch.width(text.replace('@','WWWWWWWW'))+15)//16
                check(0<count<=8 and len(page)<=3,'Overflow '+text)
                if '@'in text:
                    template=bytes(255 if char=='@'else 128+f.batch.CODES[char]for char in text)
                    blocks=[bytes([0x50+k,255])+template for k in range(count)]
                else:
                    blocks=cartridge.encode_blocks(text,count,f.batch.FONT,limit=8)
                for block in blocks:
                    marks.append(pc())
                    payload.extend(block)
                if (line,i,y)in HOLDS:
                    amount=HOLDS[line,i,y]
                    holds.append((pc(),amount))
                    payload.extend(bytes([0x2b,amount]))
            if not (line==50128 and i==0):
                waits.append((pc(),line,i))
                payload.append(0x2c)
    payload.extend(base[0x3b0000+prev:0x3b2f3b])
    end=pc()
    payload.append(0)
    check(pc()<=STOP,'Thomas overflow')
    offset=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(payload)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(base[offset:offset+len(bits)]==bytes(len(bits)),'Occupied markers')
    edits=[(FIRST,bytes(payload)),(offset,bytes(bits)),(f.slot(ID),f.event_direct.SLOT.pack(FIRST&65535,0x75,end&65535))]
    return dict(events={ID:(FIRST,end)},marks=marks,pauses=waits,holds=holds,edits=edits,lines=lines)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='1b30d49698b000fd92e972f67565d9d85065ad5d501570d06e2d853ea65b272f'
FINAL=ROOT/SHA[:8]
