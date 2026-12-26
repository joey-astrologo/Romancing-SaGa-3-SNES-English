"""Kalmia. The two Robin scenes outside the Yarmouth weapon shop."""
from contextlib import closing
import json
import re
import sqlite3

from . import iris_stage, freesia as f
from .remaster import check

h,r=f.h,f.r
ROOT=r.WORK/'kalmia'
parent=iris_stage.approved
PARENT=iris_stage.SHA
NATIVE={0x636:(0x3bb7a5,0x3bbc8d),0x637:(0x3bbc8d,0x3bbe13)}
SCRIPTS={0x636:(0x55dc38,0x55ea70),0x637:(0x55f158,0x55faf0)}
TABLE=0x6ca000
FIRST=0x55b900
LIMIT=0x55fc3e
LENGTH=(LIMIT-FIRST+7)//8
REGIONS={
    SCRIPTS[0x636]:'112bb5f738bfa2a9a3b49407b5d830fefa6b036fef15e4538862289c2e06833a',
    SCRIPTS[0x637]:'b4f119e837fc5d678a66d738b5d4476b859d5bc742e45c46b901c0f92a6db70e',
    (0x67a1f0,0x67a1f8):'9ff8444110da61063e40855c138cc948033327c98cf8459013045654a8510791',
    (TABLE,TABLE+LENGTH):'f6f588ae6330ba185d4351936b73d11f55c79abe53e5de0fd37b69b9662f1c09',
}
DISPATCH={
    0x542000:'905679cb210de2892a7b86a49f7adb2c6edca4b1e0bf609cb077f3216b607016',
    0x415800:'c57c057fcf51a5a38f2f7b26ca3eb37b4949fed34c7209467075ff64232e395f',
    0x5d1000:'62c37b8c9c1d505f201e80ee771e79472d461f9f1d1f222d7a3ce76b418f4de0',
    0x5d3000:'9bb3b55ce900a1a5040dfa08ee6a13380347e62be4648205b4bf2bf129139e0f',
    0x5d6000:'a603acd3bb17a5d105d39a3417652d4bdba68c2748bf625ec61f2be0adb89b23',
    0x67a200:'8a9a0c76f58d5574f0384384cdcb365ce139c353b8395f2c3811979e3dd5735b',
}
LINES=(79761,79804,79830,79835,79842,79898,79912,79917,79928,79998,80009,80082,
       80089,80094,80103,80108,80120,80126,80142,80162,80215,80224,80272)
SPEAKERS=(79842,80272)


def guard(base):
    stock=r.rom_bytes()
    for (lo,hi),digest in REGIONS.items():
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000] and
              r.sha(base[lo:hi])==digest,'Occupied mirror '+hex(lo))
    for at,digest in DISPATCH.items():
        check(r.sha(base[at:at+64])==digest,'Changed reader '+hex(at))
    check(base[0x67a50a:0x67a50c]==h('3efc') and base[0x5d3180:0x5d3182]==h('e5b8'),'Changed high bounds')
    check(base[0x3c81ce:0x3c81dd]==base[0x7c81ce:0x7c81dd]==h('9dafae9dafaee855f872f5655b52e7'),
          'Changed 9F3 literal')
    for image in (base,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x55\x67\x6c]))',image,re.S):
            if m.start()in (0x3c81d2,0x7c81d2):
                check(m[1]==h('aee855')and image[m.start()-4:m.start()+11]==h('9dafae9dafaee855f872f5655b52e7'),
                      'Changed 9F3 literal')
                continue
            check(not any(a<=int.from_bytes(m[1],'little')<b for a,b in REGIONS),'Long reference')
    for n in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(base,f.slot(n))
        check(bank!=0x55 or hi<0xb900,'Unexpected high 55 script')
    check(base[0x384fcf:0x384fd5]==h('06369b7f0636') and
          base[0x3bb7a5:0x3bbe13]==stock[0x3bb7a5:0x3bbe13] and
          r.sha(base[0x3bb7a5:0x3bbe13])=='cb287a027dd5de282043cdde879408e8e4abafd40f4038371f1f7e6025c262d4',
          'Changed pair')
    for n,old,digest in [(0x636,(0xaa00,0xe1,0xaff5),'e50f091a82b04dc83cd3eaad2345195022e5c5a3ca7d4f5233eaa2414184cf5c'),
                         (0x637,(0x7724,0x43,0x78dd),'db137d89fe113548f9a8d076a66c1f240f63b2917a68beff45b794682eedc882')]:
        lo,page,hi=old
        bank=(page-0xc0 if page>=0xc0 else page)*65536
        check(f.event_direct.SLOT.unpack_from(base,f.slot(n))==old and r.sha(base[bank+lo:bank+hi])==digest,
              'Changed preview '+hex(n))


def extension(marks):
    """BNE on a bank other than 53 in the shared 53/55 high reader. X already indexes a byte."""
    bits=bytearray(LENGTH)
    for pc in marks:
        check(FIRST<=pc<LIMIT and not bits[(pc-FIRST)//8]&(1<<(pc%8)),'Out of bounds or repeated mark')
        bits[(pc-FIRST)//8]|=1<<(pc%8)
    # The ordinary mask reader at 41581F restores X and tests the bit with the original postfetch cursor.
    return [(0x67a21b,h('d4')),(0x67a1f0,h('bf00a06c5c1f5841')),(TABLE,bytes(bits))]


def source(image):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('SELECT code,glyph FROM glyphs')})
        rows=db.execute('select line,ja_cells,en_cells from messages where line in ('+
                        ','.join('?'for _ in LINES)+')order by line',LINES).fetchall()
        text=json.loads(db.execute('select ja_cells from messages where line=30610').fetchone()[0])[-2]
        check(text=='ファンファン、お前も来なさい。'and
              image[0x3c81ce:0x3c81dd]==image[0x7c81ce:0x7c81dd]==b''.join(rev[ch]for ch in text),
              'Not the 9F3 dialogue')
    rev.update({'へ':h('9e'),'一':h('e5'),'限':h('232a')})
    check(tuple(n for n,j,e in rows)==LINES and
          r.sha(json.dumps(rows,separators=(',',':')).encode())==
          '3c8f3bb2931457508518ccd17f715061a7c764a9f56c97eb78d158df33a3ea87','Changed Steam records')
    check(r.sha(image[0x3cd866:0x3cd99e])=='40b408ea99ea6451aa925200f4c679c9ff1bb7d854c20c32680d09ca1bf24a54'
          and image[0x3cdc45:0x3cdc4c]==h('33a9472e2e562e'),'Changed Japanese helper')
    pages,positions,voices={},{},{}
    for n,j,e in rows:
        jp,en=json.loads(j),json.loads(e)
        def encode(tokens):
            return b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols(tokens))
        def layout(tokens):
            text=''.join(tokens).replace('*newline',' ')
            return tuple(f.wrap(v,n==79761)for v in text.split('*pause')if v.strip())
        if n in SPEAKERS:
            lo,hi=((0x3bb91c,0x3bb934)if n==79842 else(0x3bbd80,0x3bbd94))
            check(en[0]==';@@@ need manual edit @@@' and [x for x in en if x][-1]=='*pause','Changed note')
            for role,hero in zip(f.SPEAKERS,f.HEROES):
                def voice(t):
                    return t[t.index('*'+hero)+1:t.index('*end'+hero)]
                voices[n,role]=layout(voice(en))
                pre='ロビンは来ないの'+('か？'if role<4 else '？') if n==79842 else '今度こそ、'
                first=('オレ','オレ','私','オレ','私','あたし','私','私')[role]
                last=('だ','だな','だな','だぜ','ね','ね','ね','ですわ')[role]
                check(voice(jp)==[pre,'*newline',first+'達の出番'+last+'！'],'Changed Japanese role')
            positions[n]=(lo,hi)
            continue
        raw=encode(jp)
        if n==80162:
            raw=raw.replace(h("232a77245a"),h("232a775a"))
        if n==79761:
            raw=raw.replace(h('c2e724d9'),h('c2e7d9')).replace(h('be60242355'),h('be602355'))
        lo,hi=NATIVE[0x636 if n<80215 else 0x637]
        check(image.count(raw,lo,hi)==1,'No unique Japanese match '+str(n))
        at=image.index(raw,lo,hi)
        positions[n]=(at,at+len(raw))
        pages[n]=layout(en)
        if n==80142:
            pages[n]=((en[0],en[2]),)
    return pages,positions,voices


def event(base):
    guard(base)
    pages,positions,voices=source(base)
    edits,marks,pauses,events,paths=[],[],[],{},{}
    def pc():
        return start+len(data)
    def emit(line):
        encoded=h(f.batch.pack(line,14)['encoded'])
        marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',encoded))
        data.extend(encoded)
    def say(blocks,wait=True):
        for j,rows in enumerate(blocks):
            if j:
                data.extend(h('4f40'))
            for index,row in enumerate(rows):
                if index:
                    data.append(0x24)
                if n in (80089,80103):
                    data.append(0x24)
                    row=' '*round((144-f.batch.width(row))/8)+row
                elif n in (79898,80142,80009):
                    row=' '*{79898:15,80142:8,80009:4}[n]+row
                emit(row)
            if j+1<len(blocks)or wait:
                pauses.append((n,pc()))
                data.append(0x2c)
    for event_id,(start,stop)in SCRIPTS.items():
        data=bytearray()
        lo,hi=NATIVE[event_id]
        for n,(at,end)in positions.items():
            if not at<hi:
                continue
            if end<=NATIVE[event_id][0]:
                continue
            check(lo<=at<end<=hi,'Out-of-order line')
            data.extend(base[lo:at])
            if n in SPEAKERS:
                for role in range(8):
                    data.extend([0x33,0xa9,role*17,0x4e,2,0x4e,0])
                    here=len(data)
                    first=len(marks)
                    say(voices[n,role],False)
                    check(0<len(data)-here<256,'Voice too long')
                    data[here-1]=len(data)-here
                    paths[n,role]=marks[first:]
                pauses.append((n,pc()))
                data.append(0x2c)
            else:
                say(pages[n],base[end-1]==0x2c or n==79761)
            lo=end
        data.extend(base[lo:hi])
        check(pc()<stop,f'Overflow {event_id:03x} {pc():06x} / {stop:06x}')
        events[event_id]=(start,pc())
        edits.extend([(start,bytes(data)),(f.slot(event_id),f.event_direct.SLOT.pack(start&65535,0x55,pc()&65535))])
    edits.extend(extension(marks))
    return dict(events=events,edits=edits,marks=marks,pauses=pauses,paths=paths,pages=pages,voices=voices)


def build(base):
    return f.yew.join(base,base,event(base)['edits'])
