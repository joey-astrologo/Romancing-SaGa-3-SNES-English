"""Muse in the dream world and her invitation to join the party afterwards."""
import json
import sqlite3
from contextlib import closing
from . import foxglove_rumor as t,delphinium as d
from .remaster import check

r,f,h,p=t.r,t.f,t.h,t.p
ROOT=r.WORK/'foxglove/muse'
AREAS={0x569:(0x75e7f8,0x75ef40),0x573:(0x75a600,0x75ada0)}
LINES={0x569:(67682,67686,67688,67693,67705,67715,67760),0x573:(68077,68101,68110,68112)}
ROLES=('julian','thomas','mikhail','khalid','sarah','ellen','catalina','monica')
PAGES={
 67682:(("I can't do","this alone..."),),67686:(('Father...',),),67688:(('Charl...',),),
 67693:(('Lady Muse!',),),
 67705:(('How did you all manage','to find me here?'),('The Dream Eater has wrested control','of my dreams. I tried crying out','for help, but I...I couldn\'t.')),
 67715:(('We drank some kinda potion','that let us enter the dream.'),
        ('We ingested serum of the Dream Eater','to join you here.'),
        ("We imbibed the Dream Eater's serum.",),
        ('We swigged a special serum to get here.',),
        ("The Dream Eater's serum allowed us",'to come to you here.'),
        ('Drank a magic potion.',"Really wasn't hard."),
        ("We drank the Dream Eater's serum.",),
        ("We drank the Dream Eater's serum,",'so we could come save you.')),
 67760:(('Really!?',),("You've risked your lives...",'For me?'),
        ('Thank you. It does my heart well','not to be alone here anymore.'),
        ('Let us face the Dream Eater','and bring an end to this nightmare.')),
 68077:(('@,','thank you for everything.'),("I've been feeling a lot better",'since the incident.'),
        ('Conquering the Dream Eater gave me','the strength to persevere.')),
 68101:(('If there is ever anything I can do','for you, do not hesitate to ask.'),),
 68110:(('Add to party.',),),68112:(('Never mind.',),)}


def source(cart):
    stock=r.rom_bytes()
    check(cart[0x3811e0:0x3811e6]==h('1010400f7305')and cart[0x3813c8:0x3813ce]==h('2316000f6905')and
          cart[0x3b7e82:0x3b8214]==stock[0x3b7e82:0x3b8214],'Changed Muse scripts')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        messages={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 67682 and 67760 or line between 68077 and 68112')}
        pos,raw,name=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=15").fetchone()
    check(set(messages)==set(PAGES)and name=='Muse'and cart[pos:pos+8]==raw==h('a1b5e5d250505050'),'Wrong Muse')
    rev.update({'一':h('e5'),'飲':h('22c1'),'病':h('23af'),'べ':h('dd'),'*NPCname $0F':h('4a0f'),
                '*member $00':h('3900')})
    def native(cells):
        return b''.join(f.sfc.control(z)or rev[z]for z in f.sfc.symbols(cells))
    def group(cells,key):
        return cells[cells.index('*'+key)+1:cells.index('*end'+key)]
    segments={67682:(0x7e83,0x7e93),67686:(0x7e95,0x7e9b),67688:(0x7e9d,0x7ea5),
              67693:(0x7ea6,0x7eac),67705:(0x7eb8,0x7eef),67715:(0x7ef0,0x7f09),
              67760:(0x7f0c,0x7f5a),68077:(0x8182,0x81cd),68101:(0x81d7,0x81ee),
              68110:(0x81f2,0x81f9),68112:(0x81fa,0x81fd)}
    for line,(jp,en)in messages.items():
        begin,end=segments[line]
        match=cart[0x3b0000+begin:0x3b0000+end]
        if line==67693:
            check(jp.pop(3)==';ミューズ','Missing Muse cue')
            en=[name if z=='*NPCname $0F'else z for z in en]
        if line==68077:
            for cells in (jp,en):
                check(group(cells,'male')==group(cells,'female'),'Different gender wording')
                cells[:cells.index('*endfemale')+1]=group(cells,'male')
            check(jp.pop()=='*pause','Missing party check')
            en=['@'if z=='*member $00'else z for z in en]
        if line==67705:
            check(jp.pop(4)=='*newline','Missing automatic break')
        if line==67715:
            check(match[:2]==h('0b76')and cart[0x3cd88d:0x3cd8a6]==h('33a912ef2e33a9034e024e0386ab2e33a9554e02ef2e51605c'),
                  'Unexpected pronoun lookup')
            for i,key in enumerate(ROLES):
                prefix=('オレ'if i in(0,3)else'あたし'if i==5 else'私')
                cells=group(jp,key)
                check(cells[0].startswith(prefix),'Wrong speaker')
                cells[0]=cells[0][len(prefix):]
                check(native(cells+['*pause'])==match[2:],'Wrong hero wording')
            en=[z for k in ROLES for z in group(en,k)]
        else:
            check(native(jp)==match,'Changed Japanese '+str(line))
        words=''.join(en).replace('*newline',' ')
        check([z.strip()for z in words.split('*pause')if z.strip()]==[' '.join(page)for page in PAGES[line]],
              'Changed Steam '+str(line))


def event(cart):
    check(r.sha(cart)==d.SHA,'Expected Delphinium')
    source(cart)
    stock=r.rom_bytes()
    free=p.free(p.n.read())
    edits,marks,paths,events,waits=[],[],{},{},{}
    for n,(first,stop)in AREAS.items():
        check(any(lo<=first<stop<=hi for lo,hi in free)and
              cart[first:stop]==stock[first-0x400000:stop-0x400000],'Occupied Muse script span')
        start=len(marks)
        waits[n]=[]
        data=bytearray()
        def pc():
            return first+len(data)
        def emit(line,page=0,pad=0):
            index=len(marks)
            wide=line in (67705,67715,67760,68077,68101)
            for i,row in enumerate(PAGES[line][page]):
                if i:
                    if (line,page)==(67760,1):
                        press(False)
                    data.append(0x24)
                count=(f.batch.width(row.replace('@','WWWWWWWW'))+15)//16
                limit=14 if wide else 8
                check(0<count<=limit,'Long Muse line '+row)
                if '@'in row:
                    template=bytes(255 if x=='@'else 128+f.batch.CODES[x]for x in row)
                    blocks=[bytes([0x50+j,0xff])+template for j in range(count)]
                else:
                    blocks=t.a.alyssum.f.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit)
                for block in blocks:
                    marks.append(pc())
                    data.extend(block)
            paths[line,page]=marks[index:]
            data.extend(h('4e0150')*pad)
        def press(clear=True):
            waits[n].append(pc())
            data.append(0x2c)
            if clear:
                data.extend(h('4f40'))
        if n==0x569:
            data.append(0x4d)
            emit(67682,pad=5)
            data.extend(h('2b4024'))
            emit(67686,pad=1)
            data.extend(h('2b4024'))
            emit(67688,pad=3)
            press(False)
            data.extend(h('2824'))
            emit(67693,pad=5)
            data.extend(cart[0x3b7eac:0x3b7eb8])
            emit(67705)
            press()
            emit(67705,1)
            press(False)
            data.append(0x28)
            for role in range(8):
                data.extend([0x33,0xa9,role*17,0x4e,2,0x4e,0])
                branch=len(data)
                emit(67715,role)
                check(len(data)-branch<256,'Long Muse voice')
                data[branch-1]=len(data)-branch
            press(False)
            data.extend(h('294f40'))
            for i in range(4):
                if i:
                    press()
                emit(67760,i)
            press(False)
            data.extend(cart[0x3b7f5a:0x3b7f6a])
        else:
            data.extend(h('4e0150'))
            for i in range(3):
                if i:
                    press()
                emit(68077,i)
            data.extend(cart[0x3b81cd:0x3b81d6])
            press()
            emit(68101)
            press(False)
            data.extend(h('4d282526'))
            emit(68110)
            data.extend(h('2426'))
            emit(68112)
            data.extend(cart[0x3b81fd:0x3b8214])
        end=pc()
        data.append(0)
        check(pc()<=stop,'Overflow '+hex(pc()))
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied event')
        events[n]=(first,end)
        at=p.HIGH+(first-0x758000)//8
        bits=bytearray((len(data)+7)//8)
        for m in marks[start:]:
            bits[(m-first)//8]|=1<<(m%8)
        check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied Muse marks')
        edits.extend([(f.slot(n),f.event_direct.SLOT.pack(first&65535,0x75,end&65535)),
                      (first,bytes(data)),(at,bytes(bits))])
    return dict(events=events,marks=marks,edits=edits,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
