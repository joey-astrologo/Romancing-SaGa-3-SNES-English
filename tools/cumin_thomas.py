"""Thomas and Julian at the pub after the audience. Event 489."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import cumin as c,name_entry
from .remaster import check

r,q,h,a=c.r,c.pub,bytes.fromhex,c.home.a
START,STOP=0x53d700,0x53dc20
BIT=0x67a9c0
SLOT=c.home.slot(0x489)
ROOT=r.WORK/'cumin-thomas'
PAGES={
    50361:(('Fate takes me to','Pidona. I wanted to','go with you...'),
           ("but I don't want to",'force the issue. In','this day and age'),
           ('the future is anything','but clear.'),
           ('Yet I hold out hope','that our paths will','cross again.')),
    50382:(('Thomas...',),)
}
REGIONS=((START,STOP,'a2fed0e9653e451afd735d51fb9661f71fab6d204baedba941cbdd50418ec503'),
         (BIT,0x67aa64,'e103b38290921e95c52f452b0849072978ecc41bd019d4607f863a095f19d2a0'),
         (0x6a3380,0x6a3600,'fa7c55735ed7f387f90fb2bd503eafbc108248897239321a0f590572b4aa295e'))


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute('select line,label,ja_cells,en_cells from messages where line in (50361,50382) order by line').fetchall()
        rev=q.c.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        name=db.execute("select raw,unity_en from slots where slot=3 and category='characters'").fetchone()
    check(r.sha(json.dumps(rows).encode())=='8f645cf2e19e2a597ace7e26f0ad99e5e649ccd03f98a2a1bb6bfdd59379d258'
          and name==(base[0x3d1498:0x3d14a0],'Thomas') and name[0]==h('95e5a08e50505050'),'Changed Steam records or slot')
    rev.update({'へ':h('9e'),'*place $00':h('3b00'),'*member $00':h('3900')})
    for (n,label,ja,en),(lo,hi) in zip(rows,((0x3b312c,0x3b317c),(0x3b317d,0x3b3182))):
        jp=[x for x in json.loads(ja)if not x.startswith(';')]
        raw=b''.join(q.c.sfc.control(x)or rev[x]for x in q.c.sfc.symbols(jp))
        check(raw==base[lo:hi],'Different source '+str(n))
        text=''.join({'*pause':'|','*newline':' ','*place $00':'Pidona','*member $00':'Thomas'}.get(x,x) for x in json.loads(en))
        check([' '.join(t.split())for t in text.split('|')]==[' '.join(page)for page in PAGES[n]]+[''],'Different words '+str(n))


def guard(base):
    check(r.sha(base[0x3b3129:0x3b3196])=='ed189c15d60ef24fbeff67f354f5b0a36c54492df1456cebb42c876750c8e760'
          and base[SLOT:SLOT+5]==bytes(5) and base[0x67a50a:0x67a50c]==h('bad6')
          and base[0x67a205:0x67a209]==h('cf0aa567') and base[0x6a259c:0x6a259e]==h('d01e')
          and base[0x6a25d0:0x6a25d4]==bytes(4),'Different 489 entry or reader')
    code=name_entry.assemble('chervil_julian')
    check(base[0x6a2530:0x6a2530+len(code)]==code,'Different shared name reader')
    stock=r.rom_bytes()
    for lo,hi,pin in REGIONS:
        check(r.sha(base[lo:hi])==pin and base[lo:hi]==stock[lo-0x400000:hi-0x400000]==base[lo-0x400000:hi-0x400000],
              'Occupied region '+hex(lo))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67\x6a]))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi,_ in REGIONS),'Occupied reference')
    for n in range(3072):
        lo,k,hi=a.event_direct.SLOT.unpack_from(base,c.home.slot(n))
        check(k!=0x53 or hi<0xd700 or lo>=0xdc20,'Script collision')


def event(base):
    guard(base)
    source(base)
    data=bytearray(base[0x3b3129:0x3b312c])
    marks,waits,calls=[],[],{}
    table,masks=bytearray(),bytearray()
    def pc():
        return START+len(data)
    def block(raw):
        marks.append(pc())
        data.extend(raw)
    def emit(text):
        cells=(a.batch.width(text)+15)//16
        check(cells<=8,'Too wide '+text)
        blocks=list(a.cartridge.encode_blocks(text,cells,a.batch.FONT,limit=8))
        first=0
        if text.startswith(('Thomas','Pidona')):
            actor=text.startswith('Thomas')
            op,raw=(h('3900'),h('95e5a08e'))if actor else (h('3b00'),h('e0d996'))
            if actor:
                data.extend(h('4f5c030404'))
            data.extend(op)
            calls[pc()]=raw
            first=len(raw)
            table.extend(struct.pack('<HHH2s2s',pc()&65535,0x3400+len(masks),0xd56d+first,raw[:2],raw[-2:]))
            masks.extend(a.name_window.default_masks(text,a.batch.FONT,cells)[:first*64])
            if actor:
                # The existing palace template reader draws the name and
                # all three periods together, including one-letter names.
                data.extend(h('4e00'))
                after=len(data)
                tpl=h('fe909090')
                check(a.batch.CODES['.']==16,'Different period')
                for i in range((a.batch.width('WWWWWWWW...')+15)//16):
                    block(bytes([0x50+i,0xff])+tpl)
                data[after-1]=len(data)-after
        for v in blocks[first:]:
            block(v)
    for n,pages in PAGES.items():
        if n==50382:
            data.append(0x29)
        for i,page in enumerate(pages):
            if i or n==50382:
                data.extend(h('4f40'))
            for j,line in enumerate(page):
                if j:
                    data.append(0x24)
                emit(line)
            waits.append(pc())
            data.append(0x2c)
    data.extend(base[0x3b3182:0x3b3196])
    limit=pc()
    bits=bytearray((STOP-START)//8)
    for pos in marks:
        bits[(pos-START)//8]|=1<<(pos%8)
    code=name_entry.assemble('cumin_thomas')
    check(limit<STOP and len(code)<=80 and len(table)==20 and len(masks)==448,'Reader or event overflow')
    edits=[(SLOT,a.event_direct.SLOT.pack(START&65535,0x53,limit&65535)),(START,bytes(data)+b'\0'),
           (BIT,bytes(bits)),(0x67a50a,struct.pack('<H',limit&65535)),(0x6a259d,h('32')),
           (0x6a25d0,h('5c80336a')),(0x6a3380,code),(0x6a33d0,struct.pack('<H',limit&65535)),
           (0x6a33e0,bytes(table)),(0x6a3400,bytes(masks))]
    return dict(events={0x489:(START,limit)},marks=marks,waits=waits,calls=calls,edits=edits)


def build(base):
    return q.c.yew.join(base,base,event(base)['edits'])
