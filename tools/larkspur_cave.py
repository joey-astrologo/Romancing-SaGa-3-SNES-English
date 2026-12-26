"""The bard in Godwin's cave. An independent extension of the Monika pilot."""
from contextlib import closing
import sqlite3
import json
from . import larkspur_monika as m,cartridge
from .remaster import check

r,h,f,p=m.r,m.h,m.f,m.p
ROOT=r.WORK/'larkspur-cave'
REGIONS=((0x758fb8,0x7595f8,(0x4a2,0x4a3,0x4a4)),(0x7554a0,0x755748,(0x8bd,0x4a9)))
BOUNDS={0x4a2:(0x3b3799,0x3b380d),0x4a3:(0x3b380d,0x3b3871),
        0x4a4:(0x3b3871,0x3b38ab),0x8bd:(0x3c477c,0x3c47ab),0x4a9:(0x3b3a6c,0x3b3a91)}
JOBS={0x4a2:(47216,47220,47236),0x4a3:(47244,47252,47266),0x4a4:(47274,47280,47285),
      0x8bd:(17319,17323,17325,17327),0x4a9:(47444,)}
PRE={47216:'4b014d283330cc04a33330aa04a3',47220:'4f1d29',47236:'',
     47244:'3336aa04a4',47252:'4f1d29',47266:'',47274:'4f1d',47280:'2b20',47285:'24',
     17319:'4d',17323:'282526',17325:'26',17327:'26',47444:'3336ac04aa480003805b0017204f244b004d28'}
POST={0x4a2:'08bd',0x4a3:'08bd',0x4a4:'08bd',0x8bd:'272a2a2f08bf4e022e2e08c108c0',0x4a9:''}
REPEAT=('I was just passing through, but','somehow ended up here and would','really rather not be.')
PAGES={
    47216:(('Might I inquire as to','your personage?'),),
    47220:(('Oh my, what is a lovely young lady','like you doing in such a drab','place as this?'),
           ("As for myself, I'm a traveling",'herald, spreading the legend','of the Matriarch.'),REPEAT),
    47236:(('Anywho...',),),
    47244:(("Where've you taken",'Lady Monika','you...scoundrel!'),),
    47252:(('What ever do you mean?',),("I'm a traveling herald,",'spreading the legend of the','Matriarch.'),REPEAT),
    47266:(('Anywho...',),),
    47274:(('Two young people all alone in','the dark...', "Now that's how a real story starts."),),
    47280:(('Heh...',),),
    47285:(('Well, anywho...',),),
    17319:(('Care for a tune?',),),
    17323:(('Sing me something new.',),),
    17325:(('Sing me an ancient tale.',),),
    17327:(("I'm fine. Thanks.",),),
    47444:(('I cannot leave without','finding Monika first.'),)}
LINES=tuple(PAGES)
PAUSED={47216,47220,47244,47252,47280,17319}


def parent():
    return m.build(m.b.read())


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'へ':h('9e'),'一':h('e5'),'古':h('22e8'),'*NPCname $06':h('4a06')})
        slot,raw,en=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=6").fetchone()
        check(base[slot:slot+8]==raw and en=='Monika','Unknown Monika')
        native={}
        for n,pages in PAGES.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            native[n]=h(PRE[n])+b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([z for z in ja if not z.startswith(';')]))
            if n==47220:
                native[n]=native[n].replace(h('ea242c'),h('ea2c'))
            if n in (47220,47252):
                native[n]=native[n].replace(h('76e8242124'),h('76e82124'))
            if n==47274:
                native[n]=native[n].replace(h('c766242314'),h('c7662314'))
            text=''.join(en).replace('*NPCname $06','Monika').replace('*newline',' ')
            check(text.count('*pause')==(len(pages)if n in PAUSED or n==47444 else 0) and
                  [' '.join(t.split())for t in text.split('*pause')if t.strip()]==[' '.join(rows)for rows in pages],
                  'Changed Steam lines '+str(n))
    for i,(lo,end)in BOUNDS.items():
        raw=b''.join(native[k]for k in JOBS[i])+h(POST[i])
        if i==0x4a9:
            check(raw[-1]==0x2c,'Missing final pause')
            raw=raw[:-1]
        check(raw==base[lo:end],f'Changed Japanese {i:03X} {raw.hex()}')


def event(base):
    check(r.sha(base)==m.SHA,'Wrong cave parent')
    source(base)
    edits,events,waits,marks,paths=[],{},{},[],{}
    free=p.free(m.b.f.n.read())
    for first,stop,jobs in REGIONS:
        check((first,stop)in free and base[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],
              'Occupied cave region')
        data=bytearray()
        def pc():
            return first+len(data)
        for number in jobs:
            start=pc()
            check(base[f.slot(number):f.slot(number)+5]==bytes(5),'Occupied event')
            for k in JOBS[number]:
                data.extend(h(PRE[k]))
                if k==47274:
                    data.extend(h('2a28'))
                if k in (47236,47266):
                    data.append(0x29)
                if k in (47236,47266,47285):
                    data.extend(h('4f40'))
                if k==47280:
                    data.append(0x24)
                at=len(marks)
                for page,rows in enumerate(PAGES[k]):
                    if page:
                        data.extend(h('4f40'))
                    limit=8 if k in (47216,47244,47444,17323,17325,17327)else 13
                    for i,line in enumerate(rows):
                        if i:
                            data.append(0x24)
                        count=(f.batch.width(line)+15)//16
                        check(1<=count<=limit,'Too wide '+line)
                        for block in cartridge.encode_blocks(line,count,f.batch.FONT,limit=limit):
                            marks.append(pc())
                            data.extend(block)
                    # Waits share the SFC input boundaries on the two-party path.
                    # 4E 01 skips its one-byte operand without drawing a glyph.
                    data.extend(h('4e0150')*{47274:4,47280:3,17319:3}.get(k,0))
                    waits[k,page]=pc()
                    if k in PAUSED:
                        data.append(0x2c)
                    elif k in (47236,47266,47285,17323,17325):
                        data.append(0x24)
                paths[k]=marks[at:]
            data.extend(h(POST[number]))
            events[number]=start,pc()
            edits.append((f.slot(number),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
            data.append(0)
        check(pc()<=stop,f'Cave script overflow {pc():06X}')
        bits=bytearray((len(data)+7)//8)
        for mark in marks:
            if first<=mark<pc():
                bits[(mark-first)//8]|=1<<(mark%8)
        addr=(p.HIGH if first>=0x758000 else p.LOW)+(first&32767)//8
        check(base[addr:addr+len(bits)]==bytes(len(bits)),'Occupied cave markers')
        edits.extend([(first,bytes(data)),(addr,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths,lines=LINES)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='f78965a11cb10e9b95af831e27b1ee3191053f57fc1ee893271b203de2144e0a'
FINAL=ROOT/SHA[:8]
