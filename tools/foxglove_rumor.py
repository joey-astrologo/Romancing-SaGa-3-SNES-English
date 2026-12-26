"""Five pub reports. Leave the shared 8B7 party and story checks in place."""
import json
import sqlite3
from contextlib import closing
from . import foxglove_pub_run as pub
from .remaster import check

a=pub.t
r,f,h,p=a.r,a.f,a.h,a.p
ROOT=a.ROOT.parent/'rumor'
FIRST,STOP=0x75e490,0x75e7e0
LINES={0x8b8:70716,0x8b9:70727,0x8ba:70733,0x8bb:70744,0x8bc:70757}
TAIL={0x8b8:'43',0x8b9:'',0x8ba:'43',0x8bb:'35168143',
      0x8bc:'36910f3396094e0436960c4336960143'}
LAYOUT={
 70716:(('The dread pirate','Black Sparrow'),('has been frequenting','Great Arch of late.')),
 70727:(("Nothin' special to",'report here.'),),
 70733:(('Red coral can be','harvested from the','Tepid Sea.'),),
 70744:(('The scuttlebutt is that',"Buné's minions have",'advanced on Loanne.'),),
 70757:(('The hoi polloi have','been whispering'),('that the dragon Gwayne','leveled a village'),
        ('at the base of','the mountain.'))}


def parent():
    return a.build(a.alyssum.read())


def source(cart):
    stock=r.rom_bytes()
    check(cart[0x3c46c3:0x3c477c]==stock[0x3c46c3:0x3c477c],'Changed pub router')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 70716 and 70757')}
    check(set(msgs)==set(LAYOUT),'New messages')
    ranges={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)if n in LINES}
    for n,line in LINES.items():
        x,y=ranges[n]
        jp,en=msgs[line]
        cells=[z for z in jp if z]
        if n!=0x8b9:
            check(cells.pop()=='*pause'and '*pause'in en,'Missing pub pause')
        native=b''.join(f.sfc.control(z)or rev[z]for z in f.sfc.symbols(cells))
        check(cart[x:y]==native+h(TAIL[n]),'Unmatched pub script '+str(line))
        words=''.join(en).replace('*newline','')
        check([s.strip()for s in words.split('*pause')if s.strip()]==[' '.join(rows)for rows in LAYOUT[line]],
              'Unmatched English '+str(line))


def event(cart):
    check(r.sha(cart)==pub.SHA,'Expected Pidona tavern')
    source(cart)
    stock=r.rom_bytes()
    check(any(lo<=FIRST<STOP<=hi for lo,hi in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied pub region')
    marks,events,edits,waits=[],{},[],{}
    data=bytearray()
    def pc():
        return FIRST+len(data)
    for n,line in LINES.items():
        start=pc()
        waits[n]=[]
        for i,page in enumerate(LAYOUT[line]):
            if i:
                data.extend(h('2c4f40'))
            for j,row in enumerate(page):
                if j:
                    data.append(0x24)
                count=(f.batch.width(row)+15)//16
                for block in a.alyssum.f.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=8):
                    marks.append(pc())
                    data.extend(block)
            if i==0:
                data.extend(h('4e0150')*{70716:14,70727:7,70744:1,70757:17}.get(line,0))
            waits[n].append(pc())
        data.extend(h(TAIL[n]))
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied event')
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Rumor overflow')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied pub selector map')
    edits.extend([(FIRST,bytes(data)),(at,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
