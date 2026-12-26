"""Stanley street, pub, and temple reports with the original DF and 95 gates."""
from contextlib import closing
import json
import sqlite3
from . import cosmos as p, larkspur_pool as bank, purslane as parent, cartridge
from .remaster import check

r,f,h=parent.r,parent.town.f,p.h
ROOT=r.WORK/'foxglove/stanley'
REGIONS=((0x73a210,0x73ac70,tuple(range(0x24,0x2e))),(0x73ac88,0x73b230,(0x37,0x38)))
ACTORS={0x24:0x382082,0x25:0x38208a,0x26:0x382090,0x27:0x382096,
        0x28:0x3821d3,0x29:0x3821dc,0x2f:0x382106,0x37:0x3820f8}
LINES={0x24:(73040,),0x25:(73051,),0x26:(73064,),0x27:(73075,),0x28:(73084,),0x29:(73097,),
       0x2a:(73106,),0x2b:(73116,),0x2c:(73130,),0x2d:(73137,),
       0x37:(73446,73449,73451,73453,73462),0x38:(73472,)}
NARROW=(0x26,0x27,0x28,0x29,0x2c,0x2d,0x37,0x38)
PAGES={
 73040:(('How dare they accuse us',"of havin' anything to do with","employin' bandits to wage our war!"),),
 73051:(('The Faros Army is a buncha',"warmongers. They'll spin up",'any fiction to seem the heroes.'),),
 73064:(('An eye for an eye,','I say!'),),
 73075:(('Those evildoers in','Faros have even taken','to hiring mercenaries!'),),
 73084:(("I'm worried to death",'about my sister who','lives over in Faros.'),),
 73097:(('Fiends in the area','were once content','to stay in the wilds,'),
        ("but lately they've had",'their eyes on the town.')),
 73106:(('The old Temple Ruins have','become home to some truly','horrendous creatures.'),),
 73116:(('The monsters around here','have been breeding like rats,',
         'and have even claimed the',"bandits' hideout as their own."),),
 73130:(('Hah! None can','withstand the might','of Stanley!'),),
 73137:(('A few more good',"men and we'd've","run 'em down!"),),
 73446:(('Welcome to the','Stanley Ovation.'),),73449:(("What's new?",),),
 73451:(('Part with ally.',),),73453:(('Banter.',),),
 73462:(('This conflict with',"Faros isn't benefitting",'anyone but Ludwig.'),),
 73472:(("I've not noticed",'anything special.'),)}
WAR='33df22002c33df11002d'
PUB='3c0a01a34f300704'
HEADS={0x24:WAR,0x25:WAR,0x26:WAR+'4d',0x27:WAR+'4d',0x28:'34d9020ad14d',
       0x29:'33958c002a3395dd002b4d',0x2c:'4d',0x2d:'4d',0x37:'4b014d'+PUB,0x38:PUB}
TAILS={0x28:'350e81',0x2a:'350e88',0x2b:'350e84'}


def source(cart):
    stock=r.rom_bytes()
    for n,at in ACTORS.items():
        check(cart[at:at+2]==n.to_bytes(2,'little'),'Wrong Stanley actor '+hex(n))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={h(k):v for k,v in db.execute('select code,glyph from glyphs')}
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            "select line,ja_cells,en_cells from messages where line between 73040 and 73137 or line between 73446 and 73472")}
    check(set(msgs)==set(PAGES),'Different Steam rows')
    glyphs[h('22e8')]='古'
    bounds={}
    for n,_,x,y in f.sfc.event_ranges(stock):
        if n==0x2f:
            check(cart[x:y]==stock[x:y]and stock[x:y].startswith(h(WAR)),'Different commander')
        if n not in LINES:
            continue
        check(cart[x:y]==stock[x:y],'Changed Stanley source')
        prefix=h(HEADS.get(n,''))
        suffix=h(TAILS.get(n,''))
        check(stock[x:y].startswith(prefix)and stock[x:y].endswith(suffix),'Different head or tail')
        if n==0x37:
            ranges=((11,20),(23,32),(33,43),(44,52),(68,97))
            check(stock[x+52:x+68]==h('272a2a2f00380039'+PUB),'Different pub destinations')
        else:
            ranges=((len(prefix),y-x-len(suffix)),)
        for line,(start,stop)in zip(LINES[n],ranges):
            jp,en=msgs[line]
            bounds[line]=(x+start,x+stop)
            native=''.join(glyphs[tok]for tok in f.sfc.tokenize(stock[x+start:x+stop]) if tok!=b'\x24')
            original=''.join(v for v in jp if not v.startswith('*'))
            check(native==original,f'{line} {native} != {original}')
            text=''.join(en).replace('*newline',' ').split('*pause')
            check([' '.join(s.split())for s in text if s.strip()]==[' '.join(page)for page in PAGES[line]],
                  'Unexpected wording '+str(line))
    return bounds


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Purslane')
    stock=r.rom_bytes()
    bounds=source(cart)
    scripts={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)}
    marks,events,edits,paths,waits=[],{},[],{},{}
    free=bank.free(bank.b.read())
    for number in range(3072):
        lo,num,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(number))
        if num==0x73:
            check(all(hi+(num<<16)<start or lo+(num<<16)>=end for start,end,_ in REGIONS),
                  'Stanley selector overlap '+hex(number))
    for first,stop,group in REGIONS:
        check(any(a<=first<stop<=b for a,b in free)and
              cart[first:stop]==stock[first-0x400000:stop-0x400000],'Occupied Stanley region')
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
                        if n==0x28 and j==2:
                            check(len(paths[line])==14,'Changed map trigger')
                            data.extend(cart[lo:hi])
                            lo=hi
                        if j:
                            data.append(0x24)
                        check(f.batch.width(row)<=(128 if n in NARROW else 208),'Overflow '+row)
                        count=(f.batch.width(row)+15)//16
                        for block in cartridge.encode_blocks(row,count,f.batch.FONT,limit=9 if n in NARROW else 14):
                            # Native map discoveries fall at 15, 27 and 47 text dispatches.
                            # Issue the same command on its original tick even mid-line.
                            if n==0x2a and len(paths[line])+j==27:
                                check(cart[lo:hi]==h(TAILS[n]),'Unexpected map unlock')
                                data.extend(cart[lo:hi])
                                lo=hi
                            paths[line].append(pc())
                            marks.append(pc())
                            data.extend(block)
                    if line in (73449,73451):
                        data.append(0x24)
                    if line in (73116,73446):
                        data.extend(h('4e0150')*(6 if line==73116 else 2))
                    waits[line].append(pc())
            data.extend(cart[lo:hi])
            check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied selector')
            events[n]=(start,pc())
            edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x73,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Overflow '+hex(pc()))
        edits.append((first,bytes(data)))
        edits.extend(bank.map_edits(cart,first,pc()-1,[m for m in marks if first<=m<pc()]))
    return dict(marks=marks,events=events,edits=edits,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
