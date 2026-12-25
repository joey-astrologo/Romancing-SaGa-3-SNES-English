"""Ellen's two questions and Julian's answers, including the declined job."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import carob_check as previous
from .remaster import check

c=previous.c
a,r,h=c.a,c.r,c.h
ROOT=r.WORK/'pepper'
START,STOP=0x53e710,0x53ee00
BIT=0x699800
NATIVE={0x478:(0x3b2919,0x3b29bd),0x479:(0x3b29bd,0x3b29d9),0x47a:(0x3b29d9,0x3b29ee)}
REGIONS=((START,STOP,'bbcc931d1b6f2551ef43a97757e4cee2be5e9a443d426792e956019670b4de6c'),
         (BIT,BIT+0x900,'730ebb8db982d0ad4f03bc6ce46f8cd642269cd1917146cf5dcaea42615e7d75'))
# Each slash in the source is a row break. A tuple separates manual pages.
LINES={
    49558:("What'd the/marquis want?",),
    49563:('He offered me a job/in the Princess Guard/to protect Lady Monika,','but I turned him down.'),
    49576:("Why'd ya do that?",),
    49582:("I'd rather be with you.",),49584:("I don't do formalities.",),
    49591:("What're you gonna/do now?",),
    49597:c.LINES[49986],49601:c.LINES[49990],
    49609:("Yeah, I'll go with ya./Who better than me/to watch your back?",),
    49626:("You're hopeless, but...","I'm glad you said no./And that you're here."),
    49639:("Yeah, that life/wouldn't've suited you,/Julian.",)}
OFFSETS={49558:(0x291a,0x292c),49563:(0x292d,0x2951),49576:(0x2952,0x295b),
         49582:(0x295e,0x2969),49584:(0x296a,0x2975),49591:(0x297d,0x2988),
         49597:(0x298c,0x2990),49601:(0x2991,0x2996),49609:(0x299f,0x29ad),
         49626:(0x29be,0x29d9),49639:(0x29da,0x29ee)}


def parent():
    base=c.build(c.parent())
    check(r.sha(base)==previous.SHA,'Unexpected Carob')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 49558 and 49639 order by line').fetchall()
        rev=c.t.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        slots=db.execute("select raw,unity_en from slots where category='characters' and slot in (0,250,251) order by slot").fetchall()
    check(slots==[(base[0x3d1480:0x3d1488],'Julian'),(base[0x3d1c50:0x3d1c58],'Want to come?'),
                  (base[0x3d1c58:0x3d1c60],'Princess Guard')],'Different names')
    rev.update({'*member $00':h('3900'),'一':h('e5')})
    enmap={'*member $00':slots[0][1],'*NPCname $FA':slots[1][1],'*NPCname $FB':slots[2][1],'*newline':' '}
    check([n for n,_,_ in rows if n not in (49579,49594)]==list(LINES),'Changed Ellen text')
    for n,ja,en in rows:
        if n not in LINES:
            check(json.loads(en)in ([''],['*newline']),'Extra choice text')
            continue
        lo,hi=OFFSETS[n]
        jp=b''.join(c.t.sfc.control(x)or rev[x]for x in c.t.sfc.symbols([x for x in json.loads(ja)if not x.startswith(';')]))
        text=''.join(enmap.get(x,x)for x in json.loads(en)).split('*pause')
        check(jp==base[0x3b0000+lo:0x3b0000+hi]and tuple(x.strip()for x in text if x.strip())==
              tuple(x.replace('/',' ')for x in LINES[n]),'Ellen source mismatch '+str(n))


def guard(base):
    stock=r.rom_bytes()
    # Move the complete B900 bitmap, leaving the apparent reference at
    # 67:AB60 intact. Only the operand of LDA long,X changes.
    check(base[0x67a21c:0x67a220]==h('bf00a667')and base.count(h('00a667'))==1 and
          base[0x67a50a:0x67a50c]==h('d3e3')and
          r.sha(base[0x67a600:0x67ab60])=='bbdb8ed894d7698e3cb3c07a3d88ea6134f9baf0a305f7965ac7556f6e4c9696',
          'Unexpected marker table')
    for k,(lo,hi)in NATIVE.items():
        slot=c.t.c.home.slot(k)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Different script or slot')
    for lo,hi,pin in REGIONS:
        check(r.sha(base[lo:hi])==pin and base[lo:hi]==stock[lo-0x400000:hi-0x400000]==base[lo-0x400000:hi-0x400000],
              'Occupied space '+hex(lo))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x69]))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi,_ in REGIONS),'Occupied reference')
    for n in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,c.t.c.home.slot(n))
        check(bank!=0x53 or hi<0xe400 or lo>=STOP%65536,'Event overlap')


def event(base):
    guard(base)
    source(base)
    data,edits,marks,events=bytearray(),[],[],{}
    bits=bytearray(0x900)
    bits[:0x560]=base[0x67a600:0x67ab60]
    def pc():
        return START+len(data)
    def block(blob):
        marks.append(pc())
        bits[(pc()-0x53b900)//8]|=1<<(pc()%8)
        data.extend(blob)
    def line(text):
        count=(a.batch.width(text)+15)//16
        check(count<=8,'Long line '+text)
        if text=='Julian.':
            index=len(data)
            data.extend(h('4f5c000000'))
        for blob in a.cartridge.encode_blocks(text,count,a.batch.FONT,limit=8):
            block(blob)
        if text=='Julian.':
            data.extend(h('4e00'))
            branch=len(data)
            data[index+3:index+5]=bytes([branch-index-5])*2
            for i in range((a.batch.width('WWWWWWWW.')+15)//16):
                block(bytes([0x50+i,0xff,0xfe,128+a.batch.CODES['.']]))
            data[branch-1]=len(data)-branch
    for k,(start,end)in NATIVE.items():
        first=pc()
        cursor=start
        for n,(lo,hi)in OFFSETS.items():
            lo+=0x3b0000
            hi+=0x3b0000
            if not start<=lo<end:
                continue
            data.extend(base[cursor:lo])
            for i,page in enumerate(LINES[n]):
                if i:
                    data.extend(h('2c24'))
                for j,text in enumerate(page.split('/')):
                    if j:
                        data.append(0x24)
                    line(text)
            if n not in (49582,49584,49597,49601):
                data.append(0x2c)
            if n in (49582,49597,49626,49639):
                data.append(0x24)
            cursor=hi
        data.extend(base[cursor:end])
        events[k]=(first,pc())
        edits.append((c.t.c.home.slot(k),a.event_direct.SLOT.pack(first&65535,0x53,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Pepper allocation')
    edits.extend([(START,bytes(data)),(BIT,bytes(bits)),(0x67a21d,BIT.to_bytes(3,'little')),
                  (0x67a50a,struct.pack('<H',pc()-1&65535))])
    return dict(events=events,marks=marks,edits=edits)


def build(base):
    return c.t.s.t.q.c.yew.join(base,base,event(base)['edits'])
