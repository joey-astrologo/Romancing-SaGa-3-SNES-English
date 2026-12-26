"""Monika seeks permission to leave Loanne, then wakes up in the cave."""
import sqlite3
import json
from contextlib import closing
from . import dianthus as b, larkspur_forest as previous,cartridge
from .remaster import check

r,h,f,p=b.r,previous.h,previous.f,previous.p
ROOT=r.WORK/'larkspur-monika'
FIRST,STOP=0x7587b0,0x758fa0
OLD,OLD_END=0x437f5e,0x437fe0
MASK=0x2dfbeb
BITS=h('0000000000000022040000000000000000')
RETAIN=(0x437f91,0x437f95,0x437f9a)
PAGES={
    51181:(('Would it be possible','for me to leave the','palace for a short time?'),),
    51186:(('I think that might be','too dangerous with','Godwin still out there.'),),
    51193:(("I'll not go far, and",'Sir Julian will be','there as my escort.'),),
    51205:(('Very well.','Return within','two hours.'),),
    51210:(('Of course.',),),
    51213:(('And one more thing.',),('Julian is now one of my','retainers. You need not','address him as "sir."')),
    47142:(('Finally awake, my lady?',),),
    47145:(('Baron!',),),
    47152:(("Don't even think of escaping,",'@.'),('The creatures haunting these','caves can be quite...voracious.'))}
LINES=tuple(n for n in PAGES if n!=47145)
JOBS={0x423:tuple(PAGES)[:6],0x4a0:tuple(PAGES)[6:]}
PRE={51181:'4d28',51186:'29',51193:'28',51205:'29',51210:'28',51213:'29',
     47142:'4f0d112c480003806b0017204f0c4f1d2b404101690017202b204800047c0b0e09172e1d024b014d29',
     47145:'28',47152:'2a2a4f1d29'}
POST={0x423:'4800030001f04f450001049f3204a0',0x4a0:'2a480003814b00172041016f0017204f07'}


def source(base):
    check(base[f.slot(0x423):f.slot(0x423)+5]==bytes(5)and base[f.slot(0x4a0):f.slot(0x4a0)+5]==h('5e7f43e07f'),
          'Changed palace or cave slot')
    check(r.sha(base[OLD:OLD_END])=='e88a32154cd0a445e15332b865a5f0ebb8cdcff74d49b71c5ad69c2c26e2681c'and
          base[MASK:MASK+len(BITS)]==BITS,'Changed early cave script or bitmap')
    check(base[0x3b11e4:0x3b11e9]==h('3380770423')and base[0x756c72:0x756c77]==h('049f3204a1'),
          'Different callers')
    for i in (0x49f,0x4a1):
        at=f.slot(i)
        check(f.event_direct.SLOT.unpack_from(base,at)==
              ((0x7488,0x75,0x7738)if i==0x49f else(0x7739,0x75,0x77a9)),'Changed forest setup')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'へ':h('9e'),'一':h('e5'),'*member $00':h('3900')})
        slot,raw,en=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=0").fetchone()
        check(base[slot:slot+8]==raw and en=='Julian','Unknown Julian')
        native={}
        for n,pages in PAGES.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            native[n]=h(PRE[n])+b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([z for z in ja if not z.startswith(';')]))
            text=''.join(en).replace('*NPCname $00','Julian').replace('*member $00','@').replace('*newline',' ')
            check(text.count('*pause')==len(pages) and
                  [' '.join(t.split())for t in text.split('*pause')if t.strip()]==[' '.join(rows)for rows in pages],
                  'Changed Steam lines '+str(n))
    for i,(lo,end)in ((0x423,(0x3b11f0,0x3b129c)),(0x4a0,(0x3b36f1,0x3b376b))):
        check(b''.join(native[k]for k in JOBS[i])+h(POST[i])==base[lo:end],'Changed Japanese '+hex(i))
    check(base[OLD:0x437f90]==native[47142]and base[0x437fa0:OLD_END]==native[47152]+h(POST[0x4a0]),
          'Unexpected retained words')


def event(base):
    check(r.sha(base)==b.SHA,'Wrong Dianthus')
    source(base)
    check((FIRST,STOP)in p.free(b.f.n.read()) and base[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],
          'Occupied region')
    edits,events,waits,marks,paths=[],{},{},[],{}
    data=bytearray()
    def pc():
        return FIRST+len(data)
    for number,lines in JOBS.items():
        start=pc()
        for k in lines:
            data.extend(h(PRE[k]))
            if k in (51193,51205,51210,51213):
                data.extend(h('4f40'))
            at=len(marks)
            for page,rows in enumerate(PAGES[k]):
                if page:
                    data.extend(h('4f40'))
                limit=13 if k==47152 else 8
                check(len(rows)<=3,'Bad panel height')
                if k==47145:
                    marks.extend(m-RETAIN[0]+pc()for m in RETAIN)
                    data.extend(base[RETAIN[0]:0x437f9f])
                else:
                    for i,line in enumerate(rows):
                        if i:
                            data.append(0x24)
                        count=(f.batch.width(line.replace('@','WWWWWWWW'))+15)//16
                        check(1<=count<=limit,'Too wide '+line)
                        if '@'in line:
                            template=bytes(255 if c=='@'else 128+f.batch.CODES[c]for c in line)
                            blocks=[bytes([0x50+j,255])+template for j in range(count)]
                        else:
                            blocks=cartridge.encode_blocks(line,count,f.batch.FONT,limit=limit)
                        for block in blocks:
                            marks.append(pc())
                            data.extend(block)
                waits[k,page]=pc()
                data.append(0x2c)
            paths[k]=marks[at:]
        data.extend(h(POST[number]))
        events[number]=start,pc()
        edits.append((f.slot(number),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Monika script overflow')
    bits=bytearray((len(data)+7)//8)
    for mark in marks:
        bits[(mark-FIRST)//8]|=1<<(mark%8)
    addr=p.HIGH+(FIRST-0x758000)//8
    check(base[addr:addr+len(bits)]==bytes(len(bits)),'Occupied marker')
    edits.extend([(FIRST,bytes(data)),(addr,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths,lines=LINES)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='a82adffbf5d961f58f305e1ee109fec78e9ee65dbc840dde89213eb642df90e4'
FINAL=ROOT/SHA[:8]
