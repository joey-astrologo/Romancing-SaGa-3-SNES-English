"""Isolate the two known Dream chest refusals from shared B55."""
import json
import sqlite3
from contextlib import closing
from . import geranium as g, foxglove_chest as chest
from .remaster import check

p,f,r,h=chest.p,chest.f,g.r,chest.h
ROOT=r.WORK/'foxglove/bag'
FIRST,STOP=0x754b50,0x755258
LINES={0x56c:(67844,16739)}
REFUSAL=(
    ("But I can't",'carry any more!'),
    ("I'm already",'over encumbered.'),
    ("But there's no way I can",'saddle any more weight.'),
    ('No way I can lug around','any more than I got.'),
    ("But I'm carrying",'so much already!'),
    ('Too bad my','bags are all full.'),
    ("I'll have to lighten",'my load first.'),
    ("But I can't possibly",'carry any more.'))


def source(cart):
    chest.source(cart)
    stock=r.rom_bytes()
    for a,b in ((0x3a4885,0x3a48a6),(0x3c08ef,0x3c0907),(0x3cca5b,0x3cca7b)):
        check(cart[a:b]==stock[a:b],'Changed shared bag caller')
    calls={k for k,_,x,y in f.sfc.event_ranges(stock)if h('0b55')in stock[x:y]}
    check(calls=={0xf8,0x56c,0x801},'New B55 caller')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        jp,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=16739').fetchone())
    parts=[]
    for role in (0,1,2,3,4,5,7,6):
        name=chest.ROLES[role]
        a=jp.index('*'+name)
        b=jp.index('*end'+name)
        text=jp[a+1:b]
        tail=('だ。','だな。','だな。','だぜ。','ね。','ね。','ね。','ですわ。')[role]
        check(text==['*item $01','！','*newline','もうアイテムが','*newline','いっぱい'+tail],
              'Changed Japanese refusal')
        parts.extend(['*'+name,'*upperART $01','*item $01','! '+' '.join(REFUSAL[role]),'*end'+name])
    check([v for v in en if v]==parts+['*pause'],'Changed Steam refusal')
    rev.setdefault('ぱ',h('2267'))
    raw=lambda words:b''.join(rev[c]for c in words)
    check(cart[0x3cca5b:0x3cca73]==h('4d283a01')+raw('！')+b'\x24'+raw('もうアイテムが')+
          b'\x24'+raw('いっぱい')+h('0b85')+raw('。')+h('177f'),'Changed refusal script')


def event(cart):
    check(r.sha(cart)==g.SHA,'Expected Geranium')
    source(cart)
    old=chest.event(chest.m.d.read())
    check(all(cart[a:a+len(b)]==b for a,b in old['edits']),'Incompatible 56C')
    stock=r.rom_bytes()
    check(any(x<=FIRST<STOP<=y for x,y in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied refusal area')
    x=chest.FIRST
    # Both failed award destinations jump forward. Put each relay
    # between the two branches and their label, unreachable on success.
    data=bytearray(cart[x:old['events'][0x56c][1]])
    check(data[:8]==h('42014e040b550b55'),'Unexpected award routing')
    marks=old['marks'][:]
    paths=dict(old['paths'])
    def land(skip,dest):
        check(0<dest-skip-2<=255,'Excess jump')
        data[skip:skip+2]=bytes([0x4e,dest-skip-2])
    pending=[4,6]
    for role in (3,5,7):
        pos=paths[role,0][0]-x
        check(data[pos-7:pos-2]==h('338e114e02')and data[pos-9]==0x4e,'Altered stage check')
        data[pos-1]+=2
        data[pos-3]+=2
        data[pos-8]+=2
        data[pos:pos]=bytes(2)
        for branch in pending:
            land(branch,pos)
        pending=[pos]
        def bump(at):
            return at+2 if at-x>=pos else at
        marks=[bump(i)for i in marks]
        paths={k:[bump(i)for i in values]for k,values in paths.items()}
    data.append(0x2e)
    land(pending[0],len(data))
    marks=[a-x+FIRST for a in marks]
    paths={k:[a-x+FIRST for a in values]for k,values in paths.items()}
    def pc():
        return FIRST+len(data)
    def branch(flag,n):
        data.extend((0x33,flag,n*17,0x4e,2,0x4e,0))
        return len(data)
    def emit(text):
        count=(f.batch.width(text)+15)//16
        for block in chest.m.t.a.alyssum.f.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=9):
            marks.append(pc())
            data.extend(block)
        return count
    data.extend(h('4d28'))
    for stage,name in enumerate(chest.NAMES):
        begin=branch(0x8e,stage)
        at=len(marks)
        emit('A '+name+'!')
        paths['item',stage]=marks[at:]
        data[begin-1]=len(data)-begin
    data.append(0x24)
    for role,words in enumerate(REFUSAL):
        begin=branch(0xa9,role)
        at=len(marks)
        if emit(words[0])<9:
            data.append(0x24)
        check(emit(words[1])<=8,'Last row scrolls')
        paths['reason',role]=marks[at:]
        data[begin-1]=len(data)-begin
    data.extend(h('177f'))
    end=pc()
    data.append(0)
    check(pc()<=STOP,'Overflow')
    at=p.LOW+(FIRST-0x750000)//8
    bits=bytearray((len(data)+7)//8)
    for addr in marks:
        bits[(addr-FIRST)//8]|=1<<(addr%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied refusal bits')
    edits=[(f.slot(0x56c),f.event_direct.SLOT.pack(FIRST&65535,0x75,end&65535)),(FIRST,bytes(data)),(at,bytes(bits))]
    return dict(events={0x56c:(FIRST,end)},marks=marks,paths=paths,edits=edits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
