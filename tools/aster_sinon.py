"""Keep the place substitution live in Ellen's first tavern line."""
from contextlib import closing
import json
import re
import sqlite3
from . import aster as a, name_entry, name_window, cartridge, batch, event_direct
from .remaster import check

p,r,h=a.p,a.r,bytes.fromhex
ROOT=r.WORK/'aster-sinon'
FIRST=0x4f86c0
SLOT=0x410000+0x47b*5
CODE,MASKS=0x6b0b80,0x6b0c00
LINES=('We should probably','get back to Sinon.','Hey, hold on.')


def source(base):
    check(r.sha(base)==a.SHA and base[0x3b29ee:0x3b2a11]==h(
        '4d5f7a5f7a3b0a662420fc7875e72c283334aa047c3333aa047c6180816420ce8163e7'),
        'Different 47B')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (49652,49664) order by line').fetchall()
        rev=a.s.f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        town=db.execute("select unity_en,raw from slots where category='places' and slot=10").fetchone()
    check(town==('Sinon',base[0x3d1e24:0x3d1e2e]) and town[1]==h('8d9aae')+b'P'*7,'Changed place')
    rev['*place $0a']=h('3b0a')
    check([n for n,j,e in rows]==[49652,49664],'Missing source')
    for (n,j,e),expected,raw in zip(rows,(' '.join(LINES[:2]),LINES[2]),
                                    (base[0x3b29ef:0x3b29fd],base[0x3b2a08:0x3b2a11]+h('2c'))):
        symbols=a.s.f.sfc.symbols([x for x in json.loads(j)if not x.startswith(';')])
        check(b''.join(a.s.f.sfc.control(x)or rev[x]for x in symbols)==raw,'Different source '+str(n))
        check(''.join(json.loads(e)).replace('*place $0a',town[0])==expected+'*pause','Steam words')


def event(base):
    source(base)
    data=bytearray(base[0x3b29ee:0x3b29ef])
    marks=[]
    def emit(text,count):
        n=(batch.width(text)+15)//16
        check(n==count or text==LINES[1] and n==count+3,'Unexpected block count')
        for raw in list(cartridge.encode_blocks(text,n,batch.FONT,limit=8))[:count]:
            marks.append(FIRST+len(data))
            data.extend(raw)
    emit(LINES[0],7)
    data.append(0x24)
    emit(LINES[1],3)
    data.extend(h('3b0a'))
    resume=FIRST+len(data)
    data.extend(base[0x3b29fc:0x3b2a08])
    emit(LINES[2],5)
    end=FIRST+len(data)
    data.append(0)
    bits=bytearray((len(data)+7)//8)
    for pos in marks:
        bits[(pos-FIRST)//8]|=1<<(pos%8)
    check(base[SLOT:SLOT+5]==bytes(5)and batch.width(LINES[1])==96,'Unexpected slot or width')
    edits=[(SLOT,event_direct.SLOT.pack(FIRST&65535,0x4f,end&65535)),(FIRST,bytes(data)),
           (p.TABLE+(FIRST-p.FIRST)//8,bytes(bits))]
    info=dict(events={0x47b:(FIRST,end)},marks=marks,edits=edits,resume=resume)
    p.validate_layer(base,info)
    return info


def reader(base,info):
    check(base[0x542100:0x542113]==h('c953d028c220ad20d5c91f16f005c93d17d06d')and
          base[0x542180:0x542190]==h('5c002c53')+bytes(12)and base[0x556000:0x556007]==h('ad1fd5c955d063'),
          'Different name path')
    check(base[CODE:MASKS+192]==r.rom_bytes()[CODE-0x400000:MASKS+192-0x400000],'Occupied mask area')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x54\x6b]))',base,re.S):
        pc=int.from_bytes(m[1],'little')
        check(not(CODE-8<=pc<MASKS+200 or 0x542178<=pc<0x542198),'Unexpected long operand')
    for n in range(3072):
        start,bank,limit=event_direct.SLOT.unpack_from(base,0x410000+n*5)
        check(bank!=0x6b or limit<0xb80 or start>=0xcc0,'Script references place hook')
    code=name_entry.assemble('aster_sinon')
    for key,val in [(h('aaaa'),info['events'][0x47b][1]),(h('bbbb'),info['resume'])]:
        check(code.count(key)==1,'Operand')
        code=code.replace(key,(val&65535).to_bytes(2,'little'))
    masks=name_window.default_masks(LINES[1],batch.FONT,6)[-192:]
    check(len(code)<128 and len(masks)==192,'Overflow')
    # A still contains the caller bank. On ordinary misses CMP plus BEQ
    # replaces the reload of D51F, and the bank 53 jump moves by 12 bytes.
    return [(0x542103,h('7c')),(0x542112,h('79')),
            (0x542180,h('c94f f004 5c036055 5c800b6b 5c002c53')),(CODE,code),(MASKS,masks)]


def build(base):
    info=event(base)
    return p.q.yew.join(base,base,info['edits']+reader(base,info))


SHA='4c6191bc59e4c6202273767a94ecacf04776fa114eb2bf939e35e3b881e45b62'
FINAL=ROOT/'paired'
u=a.route
CASES=('solo','thomas','khalid')


def inputs(case):
    if case=='solo':
        tape=u.approach()+u.s.moves('u45 l12 w20')
        return tape+u.s.moves('a3 w147 '*3+'w50'),[214750,214886,215036,215186]
    return u.inputs((case,int(case=='thomas'),150,'walk'),True)


def capture(root=FINAL,image=None):
    from concurrent.futures import ThreadPoolExecutor
    parent=a.read()
    if image is None:
        image=build(parent)
        check(r.sha(image)==SHA,'Changed Sinon trial')
    u.cold(root,image,True)
    def run(case):
        tape,shots=inputs(case)
        for label,cart,prior in [('base',parent,a.FINAL/'sisters'),('trial',image,root)]:
            path=prior/'walk/trial'/f's{u.ENTRY}.bin'
            u.c.capture(root/case/label,cart,tape,shots,state=path,ram=shots)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,CASES))
