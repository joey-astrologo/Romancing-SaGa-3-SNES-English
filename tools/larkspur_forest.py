"""Complete Julian and Monika's forest conversation after the quarters overlay."""
from contextlib import closing
import sqlite3
import json
from . import larkspur_quarters as q,cartridge
from .remaster import check

r,p,h,f,b=q.r,q.p,q.h,q.f,q.b
ROOT=r.WORK/'larkspur-forest'
FIRST,STOP=0x757488,0x757830
OLD=0x447c95
TAIL=0x447cfd
LIMIT=0x447dbf
MASK=0x2df792
OLD_BITS=h('0000000000000000000000000040044184104208010000800821080000008410220000000000')
PREFIX=h('4f0d112b48000401122506172e48000400102509172e4f0c4f1d4b0328')
PART=h('48000381920117202b204b0329')
CAVE=h('11d04f1d4f244d4b0028')
PAGES={47038:('Might I simply call you','@? My brother is','adamant I do so.'),
       47048:("Of course. That's what","everyone else calls me."),
       47057:('@...','Do you like to read?'),
       47182:('Lady Monika!',),47194:("There's something off","about this cave.",)}
PRE={47038:PREFIX,47048:h('29'),47057:h('2a2a4d28'),47182:PART,47194:CAVE}
END=h('365001')


def parent():
    return q.build(b.read())


def source(base):
    before=h('957c44bf7d')
    check(base[f.slot(0x49f):f.slot(0x49f)+5]==before and base[f.slot(0x4a1):f.slot(0x4a1)+5]==bytes(5),'Wrong forest slots')
    check(r.sha(base[OLD:LIMIT])=='2b9d17fc0b4a14ca337abcb8d9de25c58fb442f33acb8418034bf03edca246fe','Changed old English')
    check(base[MASK:MASK+len(OLD_BITS)]==OLD_BITS,'Wrong old marks')
    check(base[0x3b1297:0x3b129c]==h('049f3204a0')and base[0x756c72:0x756c77]==h('049f3204a1'),'Wrong callers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        native={}
        for n,rows in PAGES.items():
            jp,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            native[n]=PRE[n]+b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([v for v in jp if not v.startswith(';')]))
            localized=''.join(en).replace('*NPCname $00','@').replace('*NPCname $06','Monika').replace('*newline',' ')
            check(localized.count('*pause')==1 and ' '.join(localized.replace('*pause','').split())==' '.join(rows),
                  'Different English source')
    check(native[47038]+native[47048]+native[47057]==base[OLD:TAIL]==base[0x3b3622:0x3b368a],'Changed forest start')
    check(native[47182]+native[47194][:-1]+END==base[0x3b376b:0x3b3799],'Wrong cave approach')


def event(base):
    check(r.sha(base)==q.SHA,'Wrong quarters parent')
    source(base)
    check((FIRST,STOP)in p.free(b.f.n.read())and
          base[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],'Occupied forest')
    data=bytearray()
    edits,events,marks,waits,branches=[],{},[],{},{}
    def pc():
        return FIRST+len(data)
    def draw(text,limit):
        count=(f.batch.width(text.replace('@','WWWWWWWW'))+15)//16
        check(count<=limit,'Forest width '+text)
        if '@'in text:
            template=bytes(255 if c=='@'else 128+f.batch.CODES[c]for c in text)
            blocks=[bytes([0x50+i,255])+template for i in range(count)]
        else:
            blocks=cartridge.encode_blocks(text,count,f.batch.FONT,limit=limit)
        for i,block in enumerate(blocks):
            # At the cave, change quest state on the native tick and finish
            # the final three blocks while the invitation remains open.
            if k==47194 and text==PAGES[k][-1]and i==count-3:
                data.extend(END)
            marks.append(pc())
            data.extend(block)
    for n,lines in [(0x49f,(47038,47048,47057)),(0x4a1,(47182,47194))]:
        start=pc()
        for k in lines:
            data.extend(PRE[k])
            limit={47057:8,47182:5}.get(k,13)
            for j,text in enumerate(PAGES[k]):
                if j:
                    data.append(0x24)
                if '@'not in text:
                    draw(text,limit)
                    continue
                data.extend(h('3330cc4e00'))
                a=pc()
                draw(text.replace('@','Julian'),limit)
                data.extend(h('4e00'))
                m=pc()
                draw(text,limit)
                z=pc()
                check(max(z-m,m-a)<256,'Name skip')
                data[a-FIRST-1]=m-a
                data[m-FIRST-1]=z-m
                branches[k]=a,m,z
            waits[k]=pc()
            if k!=47194:
                data.append(0x2c)
        if n==0x49f:
            offset=pc()-TAIL
            data.extend(base[TAIL:LIMIT])
            relocated=[pos+offset for pos in range(TAIL,LIMIT)if base[MASK+pos//8-OLD//8]&(1<<(pos%8))]
            check(len(relocated)==21,'Lost an old letter')
            marks.extend(relocated)
        events[n]=start,pc()
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Forest overflow '+hex(pc()))
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    addr=p.LOW+(FIRST-0x750000)//8
    check(base[addr:addr+len(bits)]==bytes(len(bits)),'Occupied Cosmos marks')
    edits.extend([(FIRST,bytes(data)),(addr,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,lines=tuple(PAGES),waits=waits,branches=branches,delta=offset)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='48b51b5312755262f1610d0f77cb384d92a3221626c17d3e8fa4f0ccf9fea01a'
FINAL=ROOT/SHA[:8]
