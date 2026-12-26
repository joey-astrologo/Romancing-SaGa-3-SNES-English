"""Faros streets, the pub, and upstairs accounts on Acacia."""
from contextlib import closing
import json
import sqlite3
from . import cosmos as p, acacia as parent, cartridge
from .remaster import check

r,f,h=parent.r,parent.town.f,p.h
ROOT=r.WORK/'foxglove/faros'
REGIONS=((0x758b10,0x758fa0,(0x711,0x712,0x715)),
         (0x75a8f0,0x75ada0,(0x716,0x717,0x718,0x719)),
         (0x75d9d8,0x75dd18,(0x71a,0x71b,0x71c,0x721)))
ACTORS={0x711:0x381e3d,0x715:0x381da9,0x716:0x381db1,0x717:0x381db7,0x718:0x381dbd,
        0x719:0x381dc3,0x71a:0x381fd6,0x720:0x381f96}
LINES={0x711:(63110,63113,63115,63117,63125),0x712:(63136,),0x715:(63190,),0x716:(63203,),
       0x717:(63216,),0x718:(63229,),0x719:(63243,),0x71a:(63250,),0x71b:(63261,),
       0x71c:(63271,),0x721:(63399,)}
NARROW=(0x711,0x715,0x718,0x719,0x71b,0x721)
PAGES={
 63110:(('Welcome to','the Fiery Faros.'),),
 63113:(('Got any information?',),),63115:(('Part with ally.',),),63117:(('Banter.',),),
 63125:(('While we are','embroiled in this','war with Stanley,'),
        ('Ludwig is laughing','all the way','to the bank.')),
 63136:(('Nope. Nothing.',),),
 63190:(('Ludwig must be made','to atone for his crimes!'),),
 63203:(('Those underhanded curs from','Stanley have hired bandits to ambush','our traders en route to Lance.'),),
 63216:(('The war with Stanley rages on','without an end in sight.'),
        ('Someone will eventually emerge','the victor, but until then...')),
 63229:(('If we manage','to best Stanley,'),('then Ludwig would','likely think twice'),
        ('about messing','with us again.')),
 63243:(('Stanley is in the','process of hiring','mercenaries'),('to supplement','its forces.')),
 63250:(('I have a brother far west of here','in Stanley. I fear he\'s gotten','himself into some kind of trouble.'),),
 63261:(('Though the war','with Stanley is over,'),('many of our grievances','remain unresolved.'),
        ('Was there even','any purpose','in fighting at all?')),
 63271:(("If we can't even best Stanley,", 'then what hope do we have','of standing up to Ludwig?'),),
 63399:(("I'm gonna be rich!",'Rich, rich, rich!'),)}
WAR='33df11071b33df22071c'
HEADS={0x711:'4b014d29',0x712:'34d9020ad0',0x715:'4d',0x716:WAR,0x717:WAR,0x718:WAR+'4d',
       0x719:WAR+'4d',0x71b:'4d',0x721:'4d'}
TAILS={0x71a:'350e82'}


def source(cart):
    stock=r.rom_bytes()
    for n,at in ACTORS.items():
        check(cart[at:at+2]==n.to_bytes(2,'little'),'Wrong Faros actor '+hex(n))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={h(k):v for k,v in db.execute('select code,glyph from glyphs')}
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            "select line,ja_cells,en_cells from messages where line between 63110 and 63271 or line=63399")}
    check(set(msgs)==set(PAGES),'Different Steam rows')
    glyphs.update({h(k):v for k,v in {'2269':'望','23ee':'阻','2313':'遅'}.items()})
    bounds={}
    for n,_,x,y in f.sfc.event_ranges(stock):
        if n==0x720:
            check(cart[x:y]==stock[x:y]and stock[x:y].startswith(h('3336cc4e0207213380aa4e020721')),
                  'Different visitor branch')
        if n not in LINES:
            continue
        check(cart[x:y]==stock[x:y],'Changed Faros source')
        prefix=h(HEADS.get(n,''))
        suffix=h(TAILS.get(n,''))
        check(stock[x:y].startswith(prefix)and stock[x:y].endswith(suffix),'Different head or tail')
        if n==0x711:
            ranges=((4,13),(16,25),(26,36),(37,45),(54,83))
            check(stock[x+45:x+54]==h('272a2a2f0712071329'),'Different pub destinations')
        else:
            ranges=((len(prefix),y-x-len(suffix)),)
        for line,(start,stop)in zip(LINES[n],ranges):
            jp,en=msgs[line]
            bounds[line]=(x+start,x+stop)
            native=''.join(glyphs[tok]for tok in f.sfc.tokenize(stock[x+start:x+stop])
                           if tok not in (b'\x24',b'\x2c'))
            original=''.join(v for v in jp if not v.startswith('*'))
            check(native==original,f'{line} {native} != {original}')
            text=''.join(en).replace('*newline',' ').split('*pause')
            check([' '.join(s.split())for s in text if s.strip()]==[' '.join(page)for page in PAGES[line]],
                  'Unexpected wording '+str(line))
    return bounds


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Acacia')
    stock=r.rom_bytes()
    bounds=source(cart)
    scripts={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)}
    marks,events,edits,paths,waits=[],{},[],{},{}
    free=p.free(p.n.read())
    for number in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(number))
        if bank==0x75:
            check(all(hi+(bank<<16)<start or lo+(bank<<16)>=end for start,end,_ in REGIONS),
                  'Faros selector overlap '+hex(number))
    for first,stop,group in REGIONS:
        check(any(a<=first<stop<=b for a,b in free)and
              cart[first:stop]==stock[first-0x400000:stop-0x400000],'Occupied Faros region')
        data=bytearray()
        def pc():
            return first+len(data)
        for n in group:
            start=pc()
            lo,hi=scripts[n]
            for line in LINES[n]:
                a,b=bounds[line]
                data.extend(cart[lo:a])
                lo=b
                paths[line],waits[line]=[],[]
                for i,page in enumerate(PAGES[line]):
                    if i:
                        data.extend(h('2c4f40'))
                    for j,row in enumerate(page):
                        if j:
                            data.append(0x24)
                        check(f.batch.width(row)<=(128 if n in NARROW else 208),'Overflow '+row)
                        count=(f.batch.width(row)+15)//16
                        for block in cartridge.encode_blocks(row,count,f.batch.FONT,limit=9 if n in NARROW else 14):
                            paths[line].append(pc())
                            marks.append(pc())
                            data.extend(block)
                    if line in (63113,63115):
                        data.append(0x24)
                    # Keep the 711 menu polling tick identical on both versions.
                    if line==63110:
                        data.extend(h('4e01504e0150'))
                    waits[line].append(pc())
            data.extend(cart[lo:hi])
            check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied selector')
            events[n]=(start,pc())
            edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Overflow '+hex(pc()))
        at=(p.HIGH if first>=0x758000 else p.LOW)+(first%32768)//8
        bits=bytearray((len(data)+7)//8)
        for m in marks:
            if first<=m<pc():
                bits[(m-first)//8]|=1<<(m%8)
        check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied Faros bitmap')
        edits.extend([(first,bytes(data)),(at,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
