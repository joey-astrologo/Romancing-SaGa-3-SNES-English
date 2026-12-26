"""Loanne audiences after leaving the cave, with or without the minstrel."""
from contextlib import closing
import sqlite3
import json
from . import violet as b,larkspur_rescue as previous,cartridge
from .remaster import check

r,p,f,h=b.r,previous.p,previous.f,previous.h
ROOT=r.WORK/'larkspur-return'
REGIONS={0x4ad:(0x75be80,0x75c0e8),0x4ae:(0x75f910,0x75fb70)}
BOUNDS={0x4ad:(0x3b3f71,0x3b3fdb),0x4ae:(0x3b3fdb,0x3b4096)}
JOBS={0x4ad:(48001,),0x4ae:(48053,48083)}
ARRIVAL='363501115a48200619f324ef01f04801031318000885'
OPEN='3380884e024e044f0c4e024f4a4b014f1d29'
RETURN='0b373635003336cc04af114136810c365002'
PRE={48001:ARRIVAL+OPEN,48053:ARRIVAL+'41010f180885'+OPEN,
     48083:'2a4f34114101d40117203680094b034d4f34004101490017204f340617202b103c0513234f300901'}
POST={0x4ad:'4f06368009'+RETURN,0x4ae:'2a4f341141016d0117204f06'+RETURN}
PAGES={
    48001:(("I'm so glad no harm came to you.",),('@,','you failed in your duties as a guard;'),
           ('however, you managed to pluck','# from danger.'),('You are redeemed and forgiven.',)),
    48053:(("I'm glad you're safe.",),('@,','you may have failed in your duties','as a guard,'),
           ('but you ensured my sister came to','no harm nevertheless.'),
           ('For that, I absolve you','of your blunder.')),
    48083:(('That was a fine bit','of adventure.'),('But now I am afraid I','have elsewhere to be.'))}
LINES=tuple(PAGES)
TAGS={'@':(0,'Julian'),'#':(6,'Monika')}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev['験']=h('23a4')
        for idx,name in TAGS.values():
            slot,raw,en=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=?",(idx,)).fetchone()
            check(base[slot:slot+8]==raw and en==name,'Unknown character')
        native={}
        for n,pages in PAGES.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            native[n]=h(PRE[n])+b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([z for z in ja if not z.startswith(';')]))
            text=''.join(en).replace('*NPCname $00','@').replace('Monika','#').replace('*newline',' ')
            check(text.count('*pause')==len(pages) and
                  [' '.join(t.split())for t in text.split('*pause')if t.strip()]==[' '.join(rows)for rows in pages],
                  'Changed Steam lines '+str(n))
    for n,(lo,end)in BOUNDS.items():
        check(base[lo:end]==b''.join(native[k]for k in JOBS[n])+h(POST[n]),f'Changed Japanese {n:03X}')


def glyphs(line,limit,tag=''):
    longest=line.replace(tag,'WWWWWWWW')if tag else line
    count=(f.batch.width(longest)+15)//16
    check(1<=count<=limit,'Too wide '+line)
    if tag:
        template=bytes(255 if c==tag else 128+f.batch.CODES[c]for c in line)
        return [bytes([0x50+i,255])+template for i in range(count)]
    return list(cartridge.encode_blocks(line,count,f.batch.FONT,limit=limit))


def event(base):
    check(r.sha(base)==b.SHA,'Wrong Violet')
    source(base)
    edits,events,waits,marks,paths=[],{},{},[],{}
    free=p.free(b.f.n.read())
    for number,(first,stop)in REGIONS.items():
        check((first,stop)in free and base[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],
              'Occupied audience region')
        check(base[f.slot(number):f.slot(number)+5]==bytes(5),'Occupied audience')
        data=bytearray()
        def pc():
            return first+len(data)
        def put(blocks):
            for block in blocks:
                marks.append(pc())
                data.extend(block)
        start=len(marks)
        for k in JOBS[number]:
            data.extend(h(PRE[k]))
            at=len(marks)
            for page,rows in enumerate(PAGES[k]):
                if page:
                    data.extend(h('4f40'))
                limit=9 if k==48083 else 13
                for j,line in enumerate(rows):
                    if j:
                        data.append(0x24)
                    tag=next((key for key in TAGS if key in line),None)
                    if tag:
                        actor,stock=TAGS[tag]
                        custom=glyphs(line,limit,tag)
                        fixed=glyphs(line.replace(tag,stock),limit)
                        # 33 tests the lead. The matching 4E skips the second
                        # jump, then the live line skips the fixed alternative.
                        data.extend([0x33,0x30+actor,0xcc,0x4e,2,0x4e,2+sum(map(len,custom))])
                        put(custom)
                        data.extend([0x4e,sum(map(len,fixed))])
                        put(fixed)
                    else:
                        put(glyphs(line,limit))
                waits[k,page]=pc()
                data.append(0x2c)
            paths[k]=marks[at:]
        data.extend(h(POST[number]))
        events[number]=first,pc()
        edits.append((f.slot(number),f.event_direct.SLOT.pack(first&65535,0x75,pc()&65535)))
        data.append(0)
        check(pc()<=stop,f'Audience overflow {pc():06X}')
        bits=bytearray((len(data)+7)//8)
        for mark in marks[start:]:
            bits[(mark-first)//8]|=1<<(mark%8)
        addr=p.HIGH+(first-0x758000)//8
        check(base[addr:addr+len(bits)]==bytes(len(bits)),'Occupied audience markers')
        edits.extend([(first,bytes(data)),(addr,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths,lines=LINES)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='3fcde91f757b09bfc9b2168ba3b364ad300ef4253741a950b8298a8e40416a65'
FINAL=ROOT/SHA[:8]
