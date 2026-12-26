"""An independent Loanne town-square and Mt. Taftan script study on Nigella."""
from contextlib import closing
import json
import re
import sqlite3
from . import nigella as n, primula as p, cartridge
from .remaster import check

r,h,f=n.r,n.a.h,n.a.f
ROOT=r.WORK/'taftan-square'
REGIONS=((0x4fbfc8,0x4fc228,(0x45f,0x460,0x462)),(0x4fc278,0x4fc3d8,(0x463,)),(0x4fc420,0x4fc540,(0x464,)),
         (0x4fc5a8,0x4fc740,(0x459,)),(0x4fc8a8,0x4fcae8,(0x45a,)),(0x4fcb00,0x4fcd50,(0x45d,0x45e)),
         (0x4fd7e0,0x4fde88,(0x45b,0x45c,0x461)))
NAME={'@':('Mikhail',5,'a18785aa'),'#':('Monika',6,'a49787')}
PAGES={
    48726:(('Lord @,','our lives are forfeit','without your aid!'),),
    48740:(('Lord @ has put','out the call for valiant warriors','to assault Buné\'s lair.'),),
    48759:(('I knew a coward like Baron Godwin','would never be a match','for Lord @.'),),
    48773:(('Lord @ and Lady','# have the looks','to match their noble heritage.'),('If I had even a fraction','of their fortune...',)),
    48789:(('...though @ seems','a bit distant of late.'),),
    48802:(('Lord @ always has','our best interests at heart.'),),
    48815:(('With Lady #','now of age,',),('she is likely fending off','countless suitors.')),
    48831:(('The palace has been','off limits for weeks now.'),),
    48838:(("The heroes from Sinon\'re taking","a rest at the pub. Maybe I should","go buy them a round."),),
    48853:(('Lord @?',),),
    48863:(("Hah! You're not the","first person to","mistake me for him!"),),
    48872:(('I always wanted to climb to the','peak of Mt. Taftan','southeast of Loanne,'),('but the thick fog always denied','me that glory.')),
    48886:(("Rumors abound that the remains","of Buné's lair can still be found","in the foggy recesses of Mt. Taftan."),),
    48895:(("This man was once a famous climber.","He regaled us day in and day out","with his exploits. It's a miracle","I didn't turn to drink."),)}
LINES={0x459:(48726,),0x45a:(48740,),0x45b:(48759,),0x45c:(48773,48789),0x45d:(48802,),0x45e:(48815,),
       0x45f:(48831,),0x460:(48838,),0x461:(48853,48863),0x462:(48872,),0x463:(48886,),0x464:(48895,)}
PRE={48726:'4d',48740:'3335cc0459',48759:'33882c045a34bc040463',48773:'33882c045a',
     48789:'3336ac2e2e3335ac2e2e2c',48802:'33882c045a',48815:'33882c045a',48831:'33882c045a3335cc046133807704604d',
     48838:'',48853:'4d',48863:'34f2084e022e2e2c28',48872:'',48886:'',48895:''}
TAIL={0x462:'351688'}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 48726 and 48895 order by line').fetchall()
        check(db.execute("select slot,raw,unity_en from slots where category='characters' and slot in (5,6) order by slot").fetchall()
              ==[(i,h(raw).ljust(8,b'P'),label)for label,i,raw in NAME.values()],'Wrong royal names')
        place=db.execute("select raw,unity_en from slots where category='places' and slot=59").fetchone()
    check(place==(h('dbb5e599836922065050'),"Buné's Lair"),'Changed lair')
    rev.update({'*place $3B':h('3b3b'),'へ':h('9e'),'頃':h('22d6')})
    ja={}
    for k,j,e in rows:
        if k==48861:
            check(json.loads(e)==[';*pause'],'Unexpected command')
            continue
        ja[k]=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols([v for v in json.loads(j)if not v.startswith(';')])).removesuffix(b'\x2c')
        if k==48886:
            ja[k]=ja[k].replace(h("69242349"),h("692349"))
        if k==48872:
            ja[k]=ja[k].replace(b'\x24',b'')
        tokens={f'*NPCname ${i:02X}':sigil for sigil,(_,i,_)in NAME.items()}
        text=''.join(tokens.get(x,x)for x in json.loads(e)).replace('*newline',' ')
        check([' '.join(x.split())for x in text.split('*pause')if x.strip()]==[' '.join(page)for page in PAGES[k]],
              'English mismatch '+str(k))
    for n,_,lo,hi in f.sfc.event_ranges(r.rom_bytes()):
        if n in LINES:
            expected=b''.join(h(PRE[k])+ja[k]for k in LINES[n])+h(TAIL.get(n,''))
            check(base[lo:hi]==expected,'Japanese mismatch '+hex(n)+' '+expected.hex())
    for at,n in ((0x382862,0x45e),(0x38286b,0x45c),(0x382872,0x45d),(0x382879,0x45b),(0x382880,0x45f),
                 (0x382e6b,0x45c),(0x382e9f,0x464),(0x382ea8,0x462)):
        check(base[at:at+2]==n.to_bytes(2,'little'),'Changed town speaker')


def layer(base,*,royal=False):
    check(r.sha(base)==n.SHA,'Expected Nigella')
    source(base)
    edits,marks,events,calls,positions=[],[],{},[],{}
    for first,stop,group in REGIONS:
        if royal!=(first>=0x4fc5a8):
            continue
        data=bytearray()
        def pc():
            return first+len(data)
        def draw(text,limit):
            count=(f.batch.width(text)+15)//16
            for block in cartridge.encode_blocks(text,count,f.batch.FONT,limit=limit):
                marks.append(pc())
                data.extend(block)
        def row(text,limit):
            names=[k for k in NAME if k in text]
            if not names:
                draw(text,limit)
                return
            sigil,=names
            default,num,_=NAME[sigil]
            calls.append((numb,pc()+1,num))
            data.extend(h('4f5c')+bytes([num,0,0]))
            length=len(data)
            draw(text.replace(sigil,default),limit)
            data.extend(h('4e00'))
            alternative=len(data)
            data[length-2:length]=bytes([alternative-length])*2
            count=(f.batch.width(text.replace(sigil,'WWWWWWWW'))+15)//16
            check(count<=limit,'Live speaker too wide')
            template=bytes(254 if c==sigil else 128+f.batch.CODES[c]for c in text)
            for i in range(count):
                marks.append(pc())
                data.extend(bytes([0x50+i,255])+template)
            check(len(data)-alternative<256,'Overflow '+text)
            data[alternative-1]=len(data)-alternative
        for numb in group:
            check(not any(base[f.slot(numb):f.slot(numb)+5]),'Occupied square slot')
            lo=pc()
            for k in LINES[numb]:
                data.extend(h(PRE[k]))
                if k==48789:
                    data.extend(h('4f40'))
                positions[k]=[]
                for i,rows in enumerate(PAGES[k]):
                    if i:
                        data.extend(h('2c4f40'))
                    positions[k].append(pc())
                    for j,text in enumerate(rows):
                        if j:
                            data.append(0x24)
                        row(text,9 if k in (48726,48831,48853,48863)else 13)
                    if k==48872 and i==0:
                        data.extend(h('4e0150')*16+h(TAIL[numb]))
            check(numb not in TAIL or numb==0x462,'Unhandled flag')
            events[numb]=lo,pc()
            edits.append((f.slot(numb),f.event_direct.SLOT.pack(lo&65535,0x4f,pc()&65535)))
            data.append(0)
        check(pc()<=stop,f'Exceeded {first:X} by {pc()-stop}')
        bits=bytearray((len(data)+7)//8)
        for pos in marks:
            if first<=pos<pc():
                bits[(pos-first)//8]|=1<<(pos%8)
        edits.extend([(first,bytes(data)),(p.TABLE+(first-p.FIRST)//8,bytes(bits))])
    info=dict(edits=sorted(edits),events=events,marks=marks,calls=calls,positions=positions)
    p.validate_layer(base,info)
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x4f\x74]))',base,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not any(k-8<=addr<k+len(raw)+8 for k,raw in edits),'Prior reference '+hex(addr))
    return info


GATE=0x6b0b1c
CODE,TABLE=0x6b0f00,0x6b0f80


def dispatch(base,info):
    """Extend the final rejection from Sarah's guard, preserving all other paths."""
    p.check_reader(base)
    check(base[GATE:GATE+4]==h('5c8c1cc0')and base[0x542206:0x542210]==h('a00100 b778 cd00f0 d022'),
          'Changed prior selector')
    check(base[CODE:0x6b1100]==base[0x2b0f00:0x2b1100]==r.rom_bytes()[0x2b0f00:0x2b1100],
          'Guard storage used')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6b))',base,re.S):
        check(not CODE-8<=int.from_bytes(m[1],'little')<0x6b1108,'Potential guard reference')
    for i in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(base,f.slot(i))
        check(bank!=0x6b or hi<0xf00 or lo>=0x1100,'Guard selector collision')
    def word(val):
        return (val&65535).to_bytes(2,'little')
    table=bytearray()
    for label,pc,num in info['calls']:
        lo,hi=info['events'][label]
        check(lo<pc<hi and pc>>16==0x4f and num in (5,6),'Wrong speaker')
        table.extend(word(pc)+word(hi)+word(label))
    check(len(table)==54,'Unexpected call count')
    # X indexes six-byte tuples. The input status and registers survive both exits.
    # The existing handler chooses a live English name only for an edited speaker.
    code=h('08 48 a57a c94f d000 da c220 a2')+word(len(table)-6)
    scan=len(code)
    code+=h('a578 df800f6b d000 a57b df820f6b d000 ad1bd5 df840f6b d000 fa e220 68 28 5c062254')
    advance=len(code)
    code+=h('8a 38 e90600 aa 1000')
    reject=len(code)
    code+=h('fa e220')
    miss=len(code)
    code=bytearray(code+h('68 28 5c8c1cc0'))
    for at,target in ((7,miss),(scan+7,advance),(scan+15,reject),(scan+24,reject),(advance+7,scan)):
        check(code[at-1]in (0xd0,0x10)and code[at]==0 and -128<=target-at-1<128,'Wrong branch')
        code[at]=(target-at-1)&255
    return [(GATE,h('5c000f6b')),(CODE,bytes(code)),(TABLE,bytes(table))]


def event(base,*,names=True):
    plain=layer(base)
    if not names:
        return plain
    special=layer(base,royal=True)
    combined=dict(edits=sorted(plain['edits']+special['edits']),marks=plain['marks']+special['marks'],
                  events={**plain['events'],**special['events']},calls=special['calls'],
                  positions={**plain['positions'],**special['positions']})
    p.validate_layer(base,combined)
    combined['edits']+=dispatch(base,combined)
    return combined


def build(base,*,names=True):
    return p.q.yew.join(base,base,event(base,names=names)['edits'])


PLAIN='9eaf5a19d418f3e03c616f2926c095f1adc9e537f7780e3d4ed5ee3239e0a7cb'
SHA='f0479ed0a7ccb25b2cc98797d7b15d39f8311bb1820ab6ba7a6c29d0aef24709'
FINAL=ROOT/'paired'
RECORDS=tuple(PAGES)
