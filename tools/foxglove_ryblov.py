"""Ryblov pedestrians, tavern patrons and counter on Violet."""
from contextlib import closing
import json
import sqlite3
from . import cosmos as p,violet as parent,cartridge
from .remaster import check
r,f,h=parent.r,parent.parent.chest.f,p.h
ROOT=r.WORK/'foxglove/ryblov'
REGIONS=((0x750d60,0x751210,(0x6fb,0x6fc,0x6ff,0x701,0x702)),
         (0x75b358,0x75b840,(0x700,0x704,0x705)),
         (0x75d128,0x75d3f0,(0x703,0x706,0x707)))
ACTORS={0x6fb:0x389e7d,0x6ff:0x389e8b,0x700:0x38a024,0x701:0x389e06,0x702:0x389e0f,
        0x703:0x38a02d,0x704:0x38a03f,0x705:0x38a036,0x706:0x389e16,0x707:0x389e1d}
LINES={0x6fb:(46529,46532,46534,46536),0x6fc:(46553,),0x6ff:(46597,),0x700:(46611,),0x701:(46629,),
       0x702:(46640,),0x703:(46651,),0x704:(46658,),0x705:(46676,),0x706:(46687,),0x707:(46694,)}
NARROW=(0x6fb,0x6fc,0x703,0x706)
PAGES={
 46529:(('Welcome to','the Whadda Ryblov!'),),
 46532:(("What's the low down?",),),46534:(('Part with ally.',),),46536:(('Banter.',),),
 46553:(('The daughter','of the Rzhyev family'),('apparently ran','away from home.')),
 46597:(('The Divine Order had the nerve',"to build a tower where Naj's",'Royal Palace once stood.'),
        ("I swear on my mother's grave,", 'it stands a million times taller than me.')),
 46611:(('The Naj Desert lies','beyond Akbar Pass.'),
        ('The way is treacherous, but','many disciples of the Divine Order',
         'follow it across the desert','to the Archlord Tower.')),
 46629:(('Ryblov supported Ludwig in his','campaign, yet Pidona seems wholly','unaware of the sacrifices we made.'),),
 46640:(('Rzhyev, the leading trader in Ryblov,','puts those in Yarmouth','and Wilmington to shame.'),),
 46651:(('The Divine Order has','accumulated a great','deal of treasure—'),('but to what end?',)),
 46658:(("The Naj Kingdom's Gessiah Dynasty",'refused to convert to the Divine Order','and expelled them from their lands.'),
        ('Its leader, Tiberius, retaliated','by taking up arms and leading','his disciples into heated combat.'),
        ('In the decisive Battle of Hamar Oasis','a decade past, Naj was thoroughly','routed and collapsed into the sands.')),
 46676:(("They're calling the next Child",'of Destiny the Archlord,',"who'll be more powerful than",
         'the Matriarch or the Archfiend.'),('But will the child actually appear?',)),
 46687:(('Have you perchance','stumbled upon Tatyana?'),),
 46694:(('The lack of a clear heir','is tearing the Rzhyev family','apart at the seams.'),)}
HEADS={0x6fb:'4b014d3c0a12a34f300a01',0x6fc:'3c0a12a34f300a01',0x703:'34d9020acf4d',0x706:'4d',0x707:'4d'}
TAILS={0x6fb:'272a2a2f06fc06fd4f4f0b333c0a12a34f300a010b34',0x700:'351988'}


def source(cart):
    stock=r.rom_bytes()
    for n,at in ACTORS.items():
        check(cart[at:at+2]==n.to_bytes(2,'little'),'Wrong Ryblov actor '+hex(n))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={h(k):v for k,v in db.execute('select code,glyph from glyphs')}
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            "select line,ja_cells,en_cells from messages where line between 46529 and 46694")}
    check(set(msgs)==set(PAGES),'Different Steam rows')
    glyphs.update({h(k):v for k,v in {'2190':'徒','234b':'建','231d':'背','23ed':'倍','2296':'越','238e':'朝'}.items()})
    bounds={}
    for n,_,x,y in f.sfc.event_ranges(stock):
        if n not in LINES:
            continue
        check(cart[x:y]==stock[x:y],'Changed Ryblov source event')
        prefix=h(HEADS.get(n,''))
        suffix=h(TAILS.get(n,''))
        check(stock[x:y].startswith(prefix)and stock[x:y].endswith(suffix),'Different head or tail')
        if n==0x6fb:
            ranges=((11,20),(23,32),(33,43),(44,52))
        else:
            ranges=((len(prefix),y-x-len(suffix)),)
        for line,(start,stop)in zip(LINES[n],ranges):
            jp,en=msgs[line]
            bounds[line]=(x+start,x+stop)
            native=''.join(glyphs.get(tok,'?')for tok in f.sfc.tokenize(stock[x+start:x+stop])
                           if tok not in (b'\x24',b'\x2c'))
            original=''.join(v for v in jp if not v.startswith('*'))
            if line==46611:
                native=native.replace('ヘ','へ')
            if line==46640:
                native=native.replace('リブロフー','リブロフ一').replace('商人だヤ','商人だ。ヤ')
            check(native==original,f'{line} {native} != {original}')
            text=''.join(en).replace('*newline',' ').split('*pause')
            check([' '.join(s.split())for s in text if s.strip()]==[' '.join(page)for page in PAGES[line]],
                  'Unexpected wording '+str(line))
    return bounds


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Violet')
    stock=r.rom_bytes()
    bounds=source(cart)
    scripts={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)}
    marks,events,edits,paths,waits=[],{},[],{},{}
    free=p.free(p.n.read())
    for number in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(number))
        if bank==0x75:
            check(all(hi+(bank<<16)<start or lo+(bank<<16)>=end for start,end,_ in REGIONS),
                  'Ryblov selector overlap '+hex(number))
    for first,stop,group in REGIONS:
        check(any(a<=first<stop<=b for a,b in free)and
              cart[first:stop]==stock[first-0x400000:stop-0x400000],'Occupied Ryblov region')
        data=bytearray()
        def pc():
            return first+len(data)
        for n in group:
            start=pc()
            lo,hi=scripts[n]
            for line in LINES[n]:
                a,b=bounds[line]
                # 707's last 139-pixel row would scroll the first
                # line out of the small panel at the final pause.
                if n!=0x707:
                    data.extend(cart[lo:a])
                lo=b
                paths[line],waits[line]=[],[]
                for i,page in enumerate(PAGES[line]):
                    if i:
                        data.extend(h('2c4f40'))
                    for j,row in enumerate(page):
                        if j:
                            data.append(0x24)
                        count=(f.batch.width(row)+15)//16
                        for block in cartridge.encode_blocks(row,count,f.batch.FONT,limit=9 if n in NARROW else 14):
                            paths[line].append(pc())
                            marks.append(pc())
                            data.extend(block)
                    if line in (46532,46534):
                        data.append(0x24)
                    if line==46611 and i==1:
                        data.extend(h('4e0150'))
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
        check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied Ryblov bitmap')
        edits.extend([(first,bytes(data)),(at,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
