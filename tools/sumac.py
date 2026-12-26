"""Thomas and Khalid in Loanne. Keep the shared B8D and B8E scripts intact."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import pepper_orders as orders
from .remaster import check

p=orders.proof.k.p
a,r,h,c=p.a,p.r,p.h,p.c
ROOT=r.WORK/'sumac'
START,STOP=0x53ea00,0x53f000
NATIVE={0x466:(0x3b236a,0x3b23a5),0x467:(0x3b23a5,0x3b23cc),0x469:(0x3b23d1,0x3b2404),
        0x46f:(0x3b26fb,0x3b2738),0x470:(0x3b2738,0x3b275f),0x472:(0x3b2764,0x3b2795)}
RANGES={48916:(0x236b,0x2389),48937:(0x2391,0x2398),48939:(0x2399,0x239d),48949:(0x23a5,0x23b9),
        48981:(0x23d2,0x23de),49002:(0x23e9,0x23f5),49318:(0x26fc,0x271c),49336:(0x2724,0x272b),
        49338:(0x272c,0x2730),49348:(0x2738,0x274c),49380:(0x2765,0x2771),49389:(0x2777,0x2786)}
LINES={
    48916:(("@,","I've decided I will","journey to Pidona."),("Want to come?",)),
    48937:(('Accompany him.',),),48939:(('Part ways.',),),
    48949:(("Let's board the ship","for Pidona in Myules."),),
    48981:(("I see. That's too bad.",),),49002:(('You take care now.',),),
    49318:(("@,","I'm headed north."),("How 'bout it?","Want to come?")),
    49336:(('Go along.',),),49338:(('Stay behind.',),),
    49348:(("Let's catch the ship","from Myules","to Zweig."),),
    49380:(("Yeah, I get it.","That's too bad."),),49389:(('See ya.','Keep up the good fight.'),)}
# The third route to 46F is Ellen with Thomas already recruited, via 474.
NAMES={0:('Julian',0),4:('Sarah',2),5:('Ellen',1)}
REPLIES={0x469:{0:(48984,("I'm gonna miss ya.",)),4:(48984,("It'll be lonely","without you.",))},
         0x472:{0:(36679,("Sorry...can't this time.",)),4:(36706,("I'm so sorry,","but I can't.",)),
                5:(36706,("No can do, I'm afraid.",))}}
RECORDS=sorted(set(LINES)|{n for d in REPLIES.values()for n,_ in d.values()})


def parent():
    base=p.build(p.parent())
    check(r.sha(base)==orders.proof.SHA,'Unexpected Pepper')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line in ('+','.join('?'for _ in RECORDS)+')',RECORDS)}
        rev=c.t.sfc.reverse({h(x):v for x,v in db.execute('select code,glyph from glyphs')})
        slots=db.execute("select slot,raw,unity_en from slots where category='places' and slot in (0,9,20) order by slot").fetchall()
        actors=db.execute("select slot,raw,unity_en from slots where category='characters' and slot in (0,1,2,250) order by slot").fetchall()
    check(slots==[(i,base[0x3d1dc0+10*i:0x3d1dca+10*i],name)for i,name in ((0,'Pidona'),(9,'Myules'),(20,'Zweig'))]
          and actors==[(i,base[0x3d1480+8*i:0x3d1488+8*i],name)for i,name in
                       ((0,'Julian'),(1,'Ellen'),(2,'Sarah'),(250,'Want to come?'))],'Unexpected place or name')
    rev.update({'*member $00':h('3900'),'一':h('e5'),'へ':h('9e'),**{f'*place ${i:02x}':bytes([0x3b,i])for i,_,_ in slots}})
    enmap={'*member $00':'@','*NPCname $FA':actors[-1][-1],'*newline':' ',
           **{f'*place ${i:02x}':name for i,_,name in slots}}
    def japanese(parts):
        return b''.join(c.t.sfc.control(x)or rev[x]for x in c.t.sfc.symbols([x for x in parts if not x.startswith(';')]))
    for n,(lo,hi)in RANGES.items():
        ja,en=rows[n]
        check(japanese(ja)==base[0x3b0000+lo:0x3b0000+hi],'Wrong SFC line '+str(n))
        pages=''.join(enmap.get(x,x)for x in en).split('*pause')
        check(tuple(x.strip()for x in pages if x.strip())==tuple(' '.join(page)for page in LINES[n]),'Steam mismatch '+str(n))
    # Native endings are selected in B8D and B8E. The latter delegates
    # the two women's replies to B90. Include the caller's punctuation.
    check(base[0x3b23df:0x3b23e8]==h('5bc85c58650b8de72c')and base[0x3b2772:0x3b2776]==h('0b8ee72c')
          and base[0x3cd9eb:0x3cda3c]==r.rom_bytes()[0x3cd9eb:0x3cda3c],'Changed apology or farewell')
    endings={(0x469,0):'5bc85c58657865e7',(0x469,4):'5bc85c5865787be7',(0x472,0):'5d6e6552',
             (0x472,4):'bc717d68',(0x472,5):'bc717d655b52'}
    for k,voices in REPLIES.items():
        for role,(n,lines)in voices.items():
            actor=c.t.show.ROLES[role]
            def voice(seq):
                return seq[seq.index('*'+actor)+1:seq.index('*end'+actor)]
            ja,en=rows[n]
            check(japanese(voice(ja))==h(endings[k,role])and ''.join(voice(en))==' '.join(lines),
                  'Wrong reply '+actor+' '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(r.sha(base[START:STOP])=='608ffc770a94f64cdceda2b0ff83450f2403b5c0d420bc5fcdc93dc834bc3198'
          and base[START:STOP]==base[START-0x400000:STOP-0x400000]==stock[START-0x400000:STOP-0x400000],
          'Occupied script storage')
    check(base[0x67a50a:0x67a50c]==h('fbe9')and base[0x67a21c:0x67a220]==h('bf009869')and
          r.sha(base[p.BIT:p.BIT+0x900])=='0c5ccd242b6873c1d4cb1bc32dbdd5c8ffccb26033236dab8e5b7ea96f6b43b5',
          'Wrong marker dispatch')
    for k,(lo,hi)in NATIVE.items():
        slot=c.t.c.home.slot(k)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Changed native script')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        check(not START<=int.from_bytes(m[1],'little')<STOP,'Occupied reference')
    for n in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,c.t.c.home.slot(n))
        check(bank!=0x53 or hi<START%65536 or lo>=STOP%65536,'Event overlap')


def event(base):
    guard(base)
    source(base)
    data,edits,events,marks,waits=bytearray(),[],{},[],{}
    bits=bytearray((STOP-START)//8)
    def pc():
        return START+len(data)
    def block(blob):
        marks.append(pc())
        bits[(pc()-START)//8]|=1<<(pc()%8)
        data.extend(blob)
    def line(text):
        count=(a.batch.width(text)+15)//16
        check(count<=8,'Long line '+text)
        for blob in a.cartridge.encode_blocks(text,count,a.batch.FONT,limit=8):
            block(blob)
    def named(role):
        name,actor=NAMES[role]
        at=len(data)
        data.extend([0x4f,0x5c,actor,0,0])
        line(name+',')
        data.extend(h('4e00'))
        branch=len(data)
        data[at+3:at+5]=bytes([branch-at-5])*2
        for i in range((a.batch.width('WWWWWWWW,')+15)//16):
            block(bytes([0x50+i,0xff,0xfe,128+a.batch.CODES[',']]))
        data[branch-1]=len(data)-branch
    def emit(lines):
        for j,text in enumerate(lines):
            if j:
                data.append(0x24)
            line(text)
    def route(voices,fallback,render,leader=False):
        # Match the current protagonist for the name, grammar for the reply.
        jumps={}
        for role in voices:
            tag=(0x30+NAMES[role][1],0xcc)if leader else (0xa9,role*17)
            data.extend([0x33,*tag,0x4e,0])
            jumps[role]=len(data)
        data.extend(fallback+h('4e00'))
        exits=[len(data)]
        for role,index in jumps.items():
            check(len(data)-index<256,'Speaker branch too far')
            data[index-1]=len(data)-index
            render(role)
            if role!=next(reversed(jumps)):
                data.extend(h('4e00'))
                exits.append(len(data))
        for i in exits:
            check(len(data)-i<256,'Return too far')
            data[i-1]=len(data)-i
    def pause(code=0x2c):
        waits[k].append(pc())
        data.append(code)
    for k,(lo,hi)in NATIVE.items():
        first=pc()
        waits[k]=[]
        if k in (0x466,0x46f):
            n=48916 if k==0x466 else 49318
            firstpage,second=LINES[n]
            data.append(base[lo])
            route(REPLIES[k+3],h('3900'),named,True)
            data.append(0x24)
            emit(firstpage[1:])
            pause()
            data.append(0x24)
            emit(second)
            pause()
            yes,no=(48937,48939)if k==0x466 else (49336,49338)
            # 28 changes speaker, 33 skips the menu when already committed.
            data.extend(base[0x3b0000+RANGES[n][1]:0x3b0000+RANGES[yes][0]])
            emit(LINES[yes][0])
            data.extend(h('2426'))
            emit(LINES[no][0])
            pause(0x31)
            data.extend(base[hi-7:hi])
        elif k in (0x467,0x470):
            emit(LINES[48949 if k==0x467 else 49348][0])
            pause()
            data.extend(base[lo+20:hi])
        else:
            question,bye=(48981,49002)if k==0x469 else (49380,49389)
            data.append(base[lo])
            emit(LINES[question][0])
            pause()
            data.append(0x28)
            route(REPLIES[k],base[lo+14:0x3b0000+RANGES[bye][0]-2],lambda role:emit(REPLIES[k][role][1]))
            pause()
            data.append(0x29)
            emit(LINES[bye][0])
            pause()
            data.extend(base[0x3b0000+RANGES[bye][1]:hi])
        events[k]=(first,pc())
        edits.append((c.t.c.home.slot(k),a.event_direct.SLOT.pack(first&65535,0x53,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Sumac allocation')
    edits.extend([(START,bytes(data)),(p.BIT+(START-0x53b900)//8,bytes(bits)),
                  (0x67a50a,struct.pack('<H',pc()-1&65535))])
    return dict(events=events,marks=marks,waits=waits,edits=edits)


def build(base):
    return c.t.s.t.q.c.yew.join(base,base,event(base)['edits'])
