"""Godwin's hideout and the rescue of Monika on Geranium."""
import json
import sqlite3
from contextlib import closing
from . import geranium as b,larkspur_cave as cave,cartridge
from .remaster import check

r,p,f,h=b.r,cave.p,cave.f,cave.h
ROOT=r.WORK/'larkspur-rescue'
REGIONS={0x4a5:(0x7566f8,0x756948),0x4a6:(0x758000,0x758640),0x4a7:(0x759610,0x759810)}
JOBS={0x4a5:(47293,47300,47305),0x4a6:(47327,47341,47355,47363),0x4a7:(47381,)}
BOUNDS={0x4a5:(0x3b38ab,0x3b390a),0x4a6:(0x3b390a,0x3b39e5),0x4a7:(0x3b39e5,0x3b3a2d)}
PRE={47293:'35db884d',47300:'3336cc04a628',47305:'29',47327:'2a4f1d28',
     47341:'29',47355:'2a2a4d28',47363:'29',47381:'4d'}
POST={0x4a5:'3336aa04ab1e5c480003ff5f001720',0x4a6:'3330aa04ab1e5c480003ff5f001720',
      0x4a7:'2a480003ff3c0117204000060b39'}
PAGES={
    47293:(('Hmph. I guess this','seals my fate.'),),
    47300:(("You've lost, Godwin!",'Surrender!'),),
    47305:(('You just want to','capture me to win','favor with Mikhail!'),('Well, not today!',)),
    47327:(('Godwin, come back to Loanne','and confess to your crimes.'),
           ('You are one of the few relatives','my brother and I have left.',
            "If you return, I'm sure he'll",'show you leniency.')),
    47341:(("Monika... You've the heart",'of the Matriarch.'),
           ('But what if you knew that I was','the one that killed your','father, Frantz?')),
    47355:(('What!?',),('Then the','rumors...they','were true?')),
    47363:(('There will be no','chance of','reconciliation'),
           ('between Mikhail and me.','The jig is up.')),
    47381:(('@!','You came for me!'),('Godwin is doubtlessly','still lurking somewhere','in this cave.'))}
LINES=tuple(PAGES)


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'へ':h('9e'),'一':h('e5'),'賞':h('2374'),'縁':h('23e6'),'*member $00':h('3900'),'*NPCname $06':h('a49787')})
        slot,raw,en=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=6").fetchone()
        check(base[slot:slot+8]==raw and en=='Monika','Unknown Monika')
        native={}
        for n,pages in PAGES.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            native[n]=h(PRE[n])+b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([z for z in ja if not z.startswith(';')]))
            if n==47341:
                # Stock prints her fixed name and uses two fewer hard breaks.
                native[n]=native[n].replace(h('4a06'),h('a49787')).replace(h('652c24'),h('652c')).replace(h('2f7c24'),h('2f7c'))
            text=''.join(en).replace('*NPCname $06','Monika').replace('*member $00','@').replace('*newline',' ')
            check(text.count('*pause')==len(pages)-int(n==47363) and
                  [' '.join(t.split())for t in text.split('*pause')if t.strip()]==[' '.join(rows)for rows in pages],
                  'Changed Steam lines '+str(n))
    for i,(lo,end)in BOUNDS.items():
        raw=b''.join(native[k]for k in JOBS[i])+h(POST[i])
        check(raw==base[lo:end],f'Changed Japanese {i:03X} {raw.hex()}')


def event(base):
    check(r.sha(base)==b.SHA,'Wrong Geranium')
    source(base)
    edits,events,waits,marks,paths=[],{},{},[],{}
    free=p.free(b.f.n.read())
    for number,(first,stop)in REGIONS.items():
        check(any(a<=first<stop<=z for a,z in free)and base[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000]
              and (first&7)==0 and (first&32768)==((stop-1)&32768),'Occupied hideout region')
        data=bytearray()
        def pc():
            return first+len(data)
        check(base[f.slot(number):f.slot(number)+5]==bytes(5),'Occupied event')
        start=len(marks)
        for k in JOBS[number]:
            data.extend(h(PRE[k]))
            at=len(marks)
            for page,rows in enumerate(PAGES[k]):
                if page or k==47305:
                    data.extend(h('4f40'))
                wide=k in (47327,47341)
                limit=13 if wide else 8
                check(len(rows)<=3+wide,'Panel too tall')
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
                if k==47305 and page:
                    # Native branch to 4AB or the solo exit on the same tick.
                    data.extend(h('4e0150')*3)
                waits[k,page]=pc()
                if not(page and k in (47305,47363)):
                    data.append(0x2c)
            paths[k]=marks[at:]
        data.extend(h(POST[number]))
        events[number]=first,pc()
        edits.append((f.slot(number),f.event_direct.SLOT.pack(first&65535,0x75,pc()&65535)))
        data.append(0)
        check(pc()<=stop,f'Script overflow {pc():06X}')
        bits=bytearray((len(data)+7)//8)
        for mark in marks[start:]:
            bits[(mark-first)//8]|=1<<(mark%8)
        addr=(p.HIGH if first>=0x758000 else p.LOW)+(first&32767)//8
        check(base[addr:addr+len(bits)]==bytes(len(bits)),'Occupied hideout markers')
        edits.extend([(first,bytes(data)),(addr,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths,lines=LINES)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='89398f018432ba67300e5cd71fca74a46793f9d764cf43027bf99800cd50eebf'
FINAL=ROOT/SHA[:8]
