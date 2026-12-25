"""Khalid and Ellen after the Loanne audience, event 481."""
from contextlib import closing
import json
import re
import sqlite3
import struct

from . import chervil as c, name_entry, sfc, yew
from .remaster import check

a,r=c.show.a,c.r
ROOT=r.WORK/'chervil-scene'
START,STOP=0x53a2c8,0x53a800
SLOT=c.show.slot(0x481)
CODE,END=0x6aa930,0x6ab4b0
MASK,BOUND=0x5d11d9,0x5d1006
NATIVE=(0x3b2be8,0x3b2d4e)
h=bytes.fromhex
TOKENS={'Sarah':('4a02','8ca8','*NPCname $02'),'Pidona':('3b00','e0d996','*place $00'),
        'Julian':('4a00','a6a982ae','*NPCname $00'),'Monika':('4a06','a49787','*NPCname $06'),
        'Ellen':('4a01','85abae','*NPCname $01'),'Khalid':('3900','9ba9e5d9','*member $00')}
PAGES={
    49868:(("What went down","between you and","Sarah?"),),
    49875:(("She's decided to go to Pidona","with Tom."),
           ("I forbade her to do it, but","she looked me right in the","eye and went anyway!")),
    49885:(("She's not a baby","anymore."),
           ('Adults can make','their own decisions.')),
    49890:(("Julian's gonna be some kinda","guard for Monika, and I've","never seen him so happy."),
           ('I guess I should be happy for him.',"But I'm not.")),
    49910:(('Everybody has a path','to follow, Ellen.'),
           ('Maybe you should','start looking for','your own.')),
    49920:(("And when did you become","my dad?",),
           ("But you're probably right,","Khalid."),
           ("By the way, which way're","ya headed?")),
    49937:(('North.',),),
    49943:(("Lemme go too, then. Maybe I'll","find my path along the way."),),
}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("select line,ja_cells,en_cells from messages where label='leleh00' order by line").fetchall()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check(r.sha(json.dumps(rows).encode())=='a6df7ddd5077c98da4dd36c205acc3f7e6fb2b422f6fabdb54899c5dd68401ad'
          and list(PAGES)==[n for n,j,e in rows],'Changed Steam records')
    rev.update({'へ':h('9e'),'一':h('e5'),'*place $00':h('3b00'),'*member $00':h('3900')})
    names={v[2]:k for k,v in TOKENS.items()}
    cursor,limit=NATIVE
    ranges={}
    for n,j,e in rows:
        japanese=[v for v in json.loads(j)if not v.startswith(';')]
        raw=b''.join(sfc.control(x)or rev[x]for x in sfc.symbols(japanese))
        lo=base.index(raw,cursor,limit)
        cursor=lo+len(raw)
        ranges[n]=(lo,cursor)
        words=''.join({'*pause':'|','*newline':' ',**names}.get(x,x)for x in json.loads(e))
        check([' '.join(part.split())for part in words.split('|')]==[' '.join(p)for p in PAGES[n]]+[''],
              'Different English '+str(n))
    return ranges


def guard(base):
    stock=r.rom_bytes()
    check(base[SLOT:SLOT+5]==bytes(5) and
          r.sha(base[slice(*NATIVE)])=='26602079a738c2f96126916c88cc2808d58d0f1995bcdfbddc23a0e2b61fa4a9'
          and base[0x3b2903:0x3b2919]==h('3330cc04783332cc047b3333cc047f3334cc04812e2e'),'Different caller')
    check(r.sha(base[0x5d1000:0x5d1040])=='d17128d70a163985a074d0fef4bbba061faf86721c5716229d1124c591bf61e8'
          and base[0x5d1040:0x5d1046]==h('ad20d5c9c1a2') and not any(base[MASK-1:0x5d1280]) and
          r.sha(base[0x67e080:0x67e100])=='0d6b9e011824e97fba0c4bb4e274ffad443884144712137c4d3d781fd4449a45'
          and base[0x67cb20:0x67cb28]==h('ad1bd5c90d04d020')
          and base[0x67cb48:0x67cb4c]==h('5c80e067') and base[0x5d60c0:0x5d60c9]==h('ad20d5cf00615dd018')
          and base[0x5d60e1:0x5d60e5]==h('5ce07a5d') and base[0x5d7ae0:0x5d7ae3]==h('ad20d5') and
          r.sha(base[0x6744c0:0x674540])=='730a08094cdbcd16fa70b4325f7c8ab7d698dabcb595d5e1e80b36f265cccccc',
          'Different castle, name or punctuation guard')
    for lo,hi,digest in [(START,STOP,'abc1386d1fe2b71d87e523a1f37389f7812afc69b9d5a99a9772bf3a5f4040a8'),
                         (CODE,END,'151f4024fb75d7a4ddf924d2da7ac6351efc7227e548e3ee4e31ae9fefad94f0')]:
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000] and
              r.sha(base[lo:hi])==digest,'Mirror occupied')
    gaps=(0x67cba0,0x5d60e5)
    for k in gaps:
        q=k-0x400000
        check(base[k:k+13]==base[q:q+13]==stock[q:q+13] and
              all(p.to_bytes(3,'little')not in base for p in range(k,k+13)),'Claimed branch gap')
    spans=[(START,STOP),(MASK,0x5d1280),(CODE,END),*((k,k+13) for k in gaps)]
    for n in range(3072):
        l,b,u=a.event_direct.SLOT.unpack_from(base,c.show.slot(n))
        check(all((b<<16|u)<lo or (b<<16|l)>=hi for lo,hi in spans),'Overlapping event')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d\x67\x6a]))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi in spans),'Unexpected long reference')


def event(base,*,period=True,clear=True):
    guard(base)
    ranges=source(base)
    script,table,masks=bytearray(),bytearray(),bytearray()
    marks,waits,calls,actors=[],[],{},[]
    def pc():
        return START+len(script)
    def block(v):
        marks.append(pc())
        script.extend(v)
    def emit(text,wide):
        cells=(a.batch.width(text)+15)//16
        check(cells<=(13 if wide else 8),'Long line '+text)
        blocks=list(a.cartridge.encode_blocks(text,cells,a.batch.FONT,limit=14))
        names=[k for k in TOKENS if k in text]
        if not names:
            for v in blocks:
                block(v)
            return
        check(len(names)==1,'Two references in one line')
        word=names[0]
        token,original,_=TOKENS[word]
        op,raw=h(token),h(original)
        pos=0x3d1dc0 if word=='Pidona' else 0x3d1480+(4 if word=='Khalid'else op[1])*8
        check(base[pos:pos+len(raw)+1]==raw+b'P','Wrong name '+word)
        x=a.batch.width(text.partition(word)[0]+'W')-a.batch.width('W')
        first=max(0,min(x//16,cells-len(raw)))
        check(x+a.batch.width(word)<=16*(first+len(raw)),'Name exceeds masks '+word)
        shape=a.name_window.default_masks(text,a.batch.FONT,max(len(raw),cells))
        for v in blocks[:first]:
            block(v)
        if word=='Khalid':
            branch=len(script)
            script.extend(h('4f5c040000'))
        script.extend(op)
        calls[pc()]=word
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0xac00+len(masks),0xd56d+len(raw),raw[:2],raw[-2:]))
        masks.extend(shape[first*64:(first+len(raw))*64])
        if word=='Khalid':
            script.extend(h('4e02'))
            script[branch+3:branch+5]=bytes([len(script)-branch-5])*2
            script.extend(op)
            actors.append(pc())
        for v in blocks[first+len(raw):]:
            block(v)
    pos=NATIVE[0]
    for n,pages in PAGES.items():
        lo,hi=ranges[n]
        script.extend(base[pos:lo])
        pos=hi
        wide=n in (49875,49890,49920,49943)
        for i,page in enumerate(pages):
            if clear and (i or n not in (49868,49875)):
                script.extend(h('4f40'))
            for j,text in enumerate(page):
                if j or (i and not clear):
                    script.append(0x24)
                emit(text,wide)
            waits.append(pc())
            script.append(0x2c)
    script.extend(base[pos:NATIVE[1]])
    limit=pc()
    check(limit<STOP and len(table)==60 and len(actors)==1 and len(waits)==14 and 0x6aac00+len(masks)<=END,
          'Reader or event overflow')
    bits=bytearray(0x5d1280-MASK)
    for p in marks:
        bits[(p-START)//8]|=1<<(p%8)
    code=name_entry.assemble('chervil_scene')
    check(CODE+len(code)<=0x6aaa30 and code[0x90:0x96]==h('ad1bd5c98104'),'Reader overflow')
    edits=[(SLOT,a.event_direct.SLOT.pack(START&65535,0x53,limit&65535)),(START,bytes(script)+b'\0'),
           (MASK,bytes(bits)),(BOUND,(limit&65535).to_bytes(2,'little')),
           # The non-40D branch still has D51B in A. CMP.w + untaken BEQ
           # costs five slow cycles, just like the LDA.w it replaces.
           (0x67cb27,b'\x78'),(0x67cba0,h('c98104f0045c83e0675c30a96a')),
           (CODE,code),(0x6aaa30,struct.pack('<2H',limit&65535,*(k&65535 for k in actors))),
           (0x6aab00,bytes(table)),(0x6aac00,bytes(masks))]
    if period:
        # The 84B miss similarly has the outer event limit in A.
        edits.extend([(0x5d60c8,h('1c')),(0x5d60e5,h('c9')+(limit&65535).to_bytes(2,'little')+
                      h('f0045ce37a5d5cc0a96a'))])
    return dict(events={0x481:(START,limit)},marks=marks,waits=waits,calls=calls,actors=actors,edits=edits)


def build(base,**kwargs):
    return yew.join(base,base,event(base,**kwargs)['edits'])
