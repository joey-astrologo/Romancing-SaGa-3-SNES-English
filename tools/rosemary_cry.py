"""Steam's Show of Wonders conversation, conditional on both story flags at the inn."""
from contextlib import closing
import json
import re
import sqlite3
from . import rosemary as z, parsley_pub as pub, sfc, name_entry, yew
from .remaster import check

a,r=pub.a,z.r
ROOT=r.WORK/'tarragon/cry'
CODE,START,END=0x53ca00,0x53ca60,0x53ce00
HOOK=0x536de5
SPEAKER=0x3c55b4
LINES=(18480,18500,18520,18536,18538)
SOURCE='069eeea838cdcb2f93b06abe8c8b01adce4da8b01aa21fca4e9b720ce7d6ca27'
h=bytes.fromhex


def marker(pc):
    return 0x67a740+(pc-0x53c300)//8


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE label='__0048' AND line IN (18480,18500,18520,18536,18538) ORDER BY line").fetchall()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
    check(r.sha(json.dumps(rows).encode())==SOURCE,'Changed inn dialogue')
    rev['泣']=h('23ba')
    check(r.sha(base[0x3c559b:0x3c5628])=='7f258e1768b1d0f7f07f3b0f42d234378f2abc5e91fd480fbbad60d8f4fd3e05'
          and base[0x3cdcb3:0x3cdcba]==h('33a903c22e752e')and base[0x3cdc45:0x3cdc4c]==h('33a9472e2e562e'),
          'Unexpected speaker calls')
    def encode(seq):
        return b''.join(sfc.control(c)or rev[c]for c in sfc.symbols(seq))
    for i,(lo,hi) in enumerate([(0x3c55b8,0x3c55c6),(0x3c55cf,0x3c55e6),(0x3c55f5,0x3c55fe)]):
        text=json.loads(rows[i][1])
        for actor,c1,b6 in [('male',b'\xc2',b'\x56'),('female',b'\x75',b'')]:
            exact=base[lo:hi].replace(h('0bc1'),c1).replace(h('0bb6'),b6)
            # SFC contracts 泣いている to 泣いてる in the first question.
            cells=text[text.index('*'+actor)+1:text.index('*end'+actor)]
            if i==0:
                check(cells[-1]=='泣いているのは？','Changed contraction')
                cells[-1]='泣いてるのは？'
            check(encode(cells)==exact,f'Different speaker {i} {actor}')
    check(encode(json.loads(rows[3][1]))+b'\x26'+encode(json.loads(rows[4][1]))==base[0x3c5602:0x3c5613],
          'Changed options')
    return {n:json.loads(e)for n,j,e in rows}


def guard(base):
    orig=r.rom_bytes()
    check(base[HOOK:HOOK+4]==h('5c8c1cc0') and base[0x536d80:HOOK+4]==name_entry.assemble('parsley_dialogue'),
          'Wrong speaker fallback')
    check(base[CODE:END]==base[CODE-0x400000:END-0x400000]==orig[CODE-0x400000:END-0x400000]and
          r.sha(base[CODE:END])=='bf321c38f5d78ade447c7d88b3712d1d4d8874199bc21e8fa12bff3b77c69d58' and
          not any(base[marker(CODE):marker(END)]),'Occupied inn area')
    for i in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,0x410000+5*i)
        check(bank!=0x53 or hi<CODE%65536 or lo>=END%65536,'Existing script in inn area')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        check(not CODE<=int.from_bytes(match[1],'little')<END,'Referenced inn area')


def event(base,wide=True):
    en=source(base)
    guard(base)
    marks=[]
    data=bytearray()
    def pc():
        return START+len(data)
    def page(*lines):
        parts=[]
        for i,line in enumerate(lines):
            n=(a.batch.width(line)+15)//16
            check(n<=(14 if wide else 9),'Overflow '+line)
            if i:
                parts.append(b'\x24')
            parts.extend(a.cartridge.encode_blocks(line,n,a.batch.FONT,limit=14))
        return parts
    def emit(parts):
        for v in parts:
            if 0x50<=v[0]<=0x5f:
                marks.append(pc())
            data.extend(v)
    def choose(male,female):
        ma,fe=(sum(map(len,v))for v in (male,female))
        check(max(ma+2,fe)<256,'Inn branch too long')
        emit([h('33a9474e')+bytes([ma+2]),*male,bytes([0x4e,fe]),*female])
    data.extend(base[SPEAKER:0x3c55b6])
    data.extend(h('4f1d29' if wide else '4d29'))
    choose(page(en[18480][1]),page(en[18480][4]))
    data.extend(base[0x3c55c6:0x3c55cf])
    first=('I heard the same voice','in the Show of Wonders.')
    second=(('It reminds me of that voice','from the Show of Wonders.')if wide else
            ('It reminds me of','that voice from the','Show of Wonders.'))
    check(' '.join(first)==en[18500][1] and ' '.join(second)==en[18500][7],'Changed reflection')
    choose(page(*first),[*page(en[18500][4]),h('2c4f40'),*page(*second)])
    data.extend(base[0x3c55e6:0x3c55f5])
    def question(text):
        return page(text)if wide else page(text.split(' look')[0],'look into it.')
    choose(question(en[18520][1]),question(en[18520][4]))
    data.extend(h('2c242526' if wide else '2c4f402526'))
    emit(page(en[18536][0]))
    data.extend(h('2426'))
    emit(page(en[18538][0]))
    data.extend(base[0x3c5613:0x3c5628])
    check(pc()<END and data[:2]==h('4f24'),'Wrong inn extent')
    code=name_entry.assemble('rosemary_cry')
    check(code.count(h('a2eeee'))==1 and CODE+len(code)<=START,'Wrong inn transfer')
    code=code.replace(h('a2eeee'),b'\xa2'+(pc()&65535).to_bytes(2,'little'))
    bits=bytearray(marker(END)-marker(START))
    for k in marks:
        bits[marker(k)-marker(START)]|=1<<(k%8)
    return dict(marks=marks,end=pc(),edits=[(HOOK,h('5c00ca53')),(CODE,code),(SPEAKER,h('4f5c')),
                (START,bytes(data)+b'\0'),(marker(START),bytes(bits))])


def build(base,wide=True):
    return yew.join(base,base,event(base,wide)['edits'])
