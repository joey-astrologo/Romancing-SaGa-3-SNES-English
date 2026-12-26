"""Four workshop recruits sharing one eight-way dialogue subroutine."""
from contextlib import closing
import json
import sqlite3

from . import cosmos as p, larkspur_pool as bank, tamarind as parent, cartridge
from . import foxglove_craft as craft
from .remaster import check

r,f,h=parent.r,parent.town.f,p.h
ROOT=r.WORK/'foxglove/smiths'
SHARED=0x76e
LINES={0x2e:(73142,73157,73232),0x710:(46903,46918,47006),
       0x723:(63480,63495,63570),0x730:(78797,78812,78900)}
TOWNS={0x2e:'Stanley',0x710:'Ryblov',0x723:'Faros',0x730:'Wilmington'}
ACTORS={0x2e:(0x38210f,0xf3),0x710:(0x389e94,0xf5),0x723:(0x381e54,0xf4),0x730:(0x384c9c,0xf6)}
REGIONS={0x2e:(0x73b248,0x73b468),0x710:(0x73b9c8,0x73bc18),
         0x723:(0x73b480,0x73b7b0),0x730:(0x73bfc0,0x73c250),SHARED:(0x73c268,0x73cc30)}


def source(cart):
    """Compare each original branch with the already verified Pidona artisan."""
    stock=r.rom_bytes()
    scripts={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)}
    ref=craft.parent()
    replies=craft.source(ref)
    old=ref[0x3b61d8:0x3b61d8+188]
    check(old[-6:]==h('35f788320a71')and cart[0x3cd99e:0x3cd9b5]==ref[0x3cd99e:0x3cd9b5]
          and cart[0x3cdbd8:0x3cdbef]==ref[0x3cdbd8:0x3cdbef],'Wrong artisan references')
    for n,(at,flag)in ACTORS.items():
        lo,hi=scripts[n]
        check(cart[at-7:at+2]==stock[at-7:at+2] and cart[at-7:at-5]==bytes([0x7c,flag])
              and cart[at:at+2]==n.to_bytes(2,'little'),'Wrong actor '+hex(n))
        check(cart[lo:hi]==stock[lo:hi]==old[:-5]+bytes([flag])+old[-4:],'Changed script '+hex(n))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        def row(k):
            a,b=db.execute('SELECT ja_cells,en_cells FROM messages WHERE line=?',(k,)).fetchone()
            return json.loads(a),json.loads(b)
        pages={}
        for n,(first,reply,last)in LINES.items():
            for k,original in zip((first,reply,last),craft.SCRIPTS[0x521]):
                ja,en=row(k)
                check(ja==row(original)[0],'Different Japanese '+str(k))
                if k==reply:
                    for role,hero in zip(f.SPEAKERS,f.HEROES):
                        text=''.join(en[en.index('*'+hero)+1:en.index('*end'+hero)])
                        check(text.strip()==' '.join(replies[role][0]),'Different voice '+hero)
                    continue
                parts=[' '.join(x.split())for x in ''.join(en).replace('*newline',' ').split('*pause')if x.strip()]
                # Keep three acknowledgement stops, including the short first beat.
                if k==73232:
                    parts[:1]=["Th' lad's done quite a bit","of growin' up, hasn't he?"]
                if k==47006:
                    parts[-1:]=["Never would've thought the whelp would have it in him!",'All right—count me in!']
                pages[k]=tuple(f.wrap(text,True)for text in parts)
                check(len(parts)==(2 if k==first else 3)and ' '.join(parts)==
                      ' '.join(''.join(en).replace('*newline',' ').replace('*pause',' ').split()),'Changed words')
    return pages,replies,scripts


def vacant(cart,scripts,number):
    stock=r.rom_bytes()
    x,y=scripts[number]
    call=number.to_bytes(2,'big')
    check(x==y and call[::-1]not in cart[0x380000:0x38e100] and call[::-1]not in stock[0x380000:0x38e100],
          'Possible native selector or actor')
    for n,(x,y)in scripts.items():
        check(call not in stock[x:y]and call not in cart[x:y],f'Possible caller {n:X}')
        lo,bank_id,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(n))
        if bank_id:
            check(call not in cart[(bank_id<<16)+lo:(bank_id<<16)+hi],f'Possible expanded caller {n:X}')


def event(cart,*,inline=None):
    check(r.sha(cart)==parent.SHA,'Expected Tamarind')
    stock=r.rom_bytes()
    pages,replies,scripts=source(cart)
    if inline is None:
        vacant(cart,scripts,SHARED)
    regions=REGIONS if inline is None else {inline:REGIONS[SHARED]}
    edits,marks,events,pieces,waits,calls=[],[],{},{},{},{}
    free=bank.free(bank.b.read())
    for n in range(3072):
        lo,bank_id,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(n))
        if bank_id==0x73:
            check(all(0x730000+hi<a or 0x730000+lo>=b for a,b in regions.values()),'Selector collision')
    for n,(start,stop)in regions.items():
        check(any(a<=start<stop<=b for a,b in free) and cart[start:stop]==stock[start-0x400000:stop-0x400000],
              'Occupied region '+hex(start))
        data=bytearray()
        waits[n]=[]
        def pc():
            return start+len(data)
        def emit(key,rows):
            begin=len(marks)
            for i,row in enumerate(rows):
                if i:
                    data.append(0x24)
                count=(f.batch.width(row)+15)//16
                for block in cartridge.encode_blocks(row,count,f.batch.FONT,limit=13):
                    marks.append(pc())
                    data.extend(block)
            pieces[key]=(rows,marks[begin:])
        def press(fresh=False):
            waits[n].append(pc())
            data.append(0x2c)
            if fresh:
                data.extend(h('4f40'))
        def voices():
            for role,(rows,)in replies.items():
                data.extend([0x33,0xa9,17*role,0x4e,2,0x4e,0])
                pos=len(data)
                emit(('voice',role),rows)
                check(0<len(data)-pos<256,'Oversized voice')
                data[pos-1]=len(data)-pos
        if n==SHARED:
            voices()
        else:
            first,_,last=LINES[n]
            emit((first,0),pages[first][0])
            press(True)
            emit((first,1),pages[first][1])
            data.extend(h('33c0002e2e'))
            press()
            data.append(0x28)
            if inline is None:
                data.extend(SHARED.to_bytes(2,'big'))
                calls[n]=pc()
            else:
                voices()
            press()
            data.extend(h('294f40'))
            for i,rows in enumerate(pages[last]):
                emit((last,i),rows)
                press(i<2)
            data.extend([0x35,ACTORS[n][1],0x88,0x32,0x0a,0x71])
        check(pc()<stop,'Overflow '+hex(n)+' '+hex(pc()))
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied selector')
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x73,pc()&65535)))
        edits.append((start,bytes(data)+b'\0'))
        edits.extend(bank.map_edits(cart,start,pc(),[m for m in marks if start<=m<pc()]))
    return dict(marks=marks,events=events,edits=edits,pieces=pieces,waits=waits,calls=calls)


def build(cart,*,inline=None):
    return p.q.yew.join(cart,cart,event(cart,inline=inline)['edits'])
