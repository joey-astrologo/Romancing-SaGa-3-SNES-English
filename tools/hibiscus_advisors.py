"""Throne departure, maximum Domestic ratings and three funded invitations."""
from contextlib import closing
import json
import re
import sqlite3
from . import hibiscus_help as help_text,primrose
from .remaster import check

g,r,h,batch,k=help_text.g,help_text.r,help_text.hexbytes,help_text.batch,help_text.kalmia
PARENT=primrose.SHA
ROOT=r.WORK/'hibiscus/advisors'
NATIVE={0x938:(0x3c62e5,0x3c62f2),0x954:(0x3c6b21,0x3c6b3e),0x956:(0x3c6b5c,0x3c6bd1),
        0x957:(0x3c6bd1,0x3c6c4b),0x958:(0x3c6c4b,0x3c6ce6)}
AREAS={(0x55f058,0x55f150):(0x938,0x954),(0x55f570,0x55faf0):(0x956,0x957,0x958)}
LINES={0x938:(54773,),0x954:(55565,),0x956:(55596,55607,55609),0x957:(55637,55646,55648),
       0x958:(55675,55689,55691)}
POSITIONS={54773:(0x62e5,0x62ee),55565:(0x6b2a,0x6b34),55596:(0x6b6c,0x6b97),
           55607:(0x6b9b,0x6b9f),55609:(0x6ba0,0x6ba5),55637:(0x6be1,0x6c14),
           55646:(0x6c18,0x6c1c),55648:(0x6c1d,0x6c22),55675:(0x6c5b,0x6ca5),
           55689:(0x6ca9,0x6cb2),55691:(0x6cb3,0x6cba)}
RECORDS=sorted(POSITIONS)
PAGES={
    54773:(('Not necessary.',),),
    55565:(("Maybe I'll head out.",),),
    55596:(('Milord, large-scale military drills',
            'could provide our troops with',
            'invaluable experience.'),
           ('A 10,000 aurum cost seems like a',
            'pittance for such an opportunity.')),
    55637:(('Milord, preparations have been',
            'made to lure out the Ryblov Army.',
            'All we need now is 10,000 aurums.'),),
    55675:(('Milord, soldiers affiliated with',
            'the Divine Order have advanced',
            'on the conquered outpost.'),
           ("We'll need 10,000 aurums to",
            'send adequate reinforcements.')),
}
LABELS={55607:'Make it so.',55609:"It's a waste of funds.",55646:'Make it so.',55648:"It's a waste of funds.",
        55689:'Send reinforcements.',55691:'Surrender the outpost.'}
UPPER=(55607,55646,55689)


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(s):v for s,v in db.execute('select code,glyph from glyphs')})
        rev.update({s:h(v)for s,v in {**help_text.EXTRA,'援':'2317'}.items()})
        for line,(a,b)in POSITIONS.items():
            j,e=db.execute('select ja_cells,en_cells from messages where line=?',(line,)).fetchone()
            ja,en=json.loads(j),[c for c in json.loads(e)if c]
            raw=b''.join(g.sfc.control(z)or rev[z]for z in g.sfc.symbols(ja))
            if line==54773:
                raw=raw[:1]+b'\x50'+raw[1:]
            if line==55675:
                raw=raw.replace(h('5db8245dba'),h('5db85dba'))
            check(cart[0x3c0000+a:0x3c0000+b]==raw,'Changed source '+str(line))
            if line in LABELS:
                expected=[LABELS[line]]+(['*newline']if line in UPPER else [])
            elif line==55637:
                page=PAGES[line][0]
                expected=[' '.join(page[:2]),'*newline',page[-1],'*pause']
            else:
                expected=['*newline']if line==54773 else []
                for i,page in enumerate(PAGES[line]):
                    if i:
                        expected.append('*newline')
                    expected.extend((' '.join(page),'*pause'))
            check(en==expected,'Incorrect words or pauses '+str(line))


def bitmap(lo,hi):
    return k.TABLE+(lo-k.FIRST)//8,k.TABLE+(hi-k.FIRST)//8


def guard(cart):
    check(r.sha(cart)==PARENT,'Wrong Primrose cartridge')
    stock=r.rom_bytes()
    pointers=list(g.sfc.pointers(stock))
    check(NATIVE=={n:(pointers[n-1][3],pointers[n][3])for n in NATIVE},'Wrong original boundary')
    check(cart[0x67a1f0:0x67a1f8]==h('bf00a06c5c1f5841')and cart[0x67a21b]==0xd4 and
          cart[0x67a50a:0x67a50c]==h('3efc'),'Wrong marker reader')
    reserved=list(AREAS)
    for a,b in AREAS:
        check(k.FIRST<=a<b<=k.LIMIT and a%8==b%8==0 and
              cart[a:b]==cart[a-0x400000:b-0x400000]==stock[a-0x400000:b-0x400000],'Occupied invitation mirror')
        lo,hi=bitmap(a,b)
        check(not any(cart[lo:hi]),'Occupied invitation markers')
        reserved.append((lo,hi))
    for data in (cart,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x55\x6c]))',data,re.S):
            check(all(not a<=int.from_bytes(m[1],'little')<b for a,b in reserved),'Invitation reference')
    for n in range(3072):
        a,bank,z=g.engine.event_direct.SLOT.unpack_from(cart,g.home.slot(n))
        check(all((bank<<16|z)<lo or (bank<<16|a)>=hi for lo,hi in AREAS),'Invitation collision')
        if n in NATIVE:
            lo,hi=NATIVE[n]
            check(a==bank==z==0 and stock[lo:hi]==cart[lo:hi],'Changed invitation script')
    check(cart[0x3c6b3e:0x3c6b5c]==stock[0x3c6b3e:0x3c6b5c]and
          cart[0x3c7088:0x3c709e]==stock[0x3c7088:0x3c709e],'Changed advisor dispatch')


def event(cart):
    guard(cart)
    source(cart)
    events,edits,marks,positions={},[],[],{}
    for (lo,hi),group in AREAS.items():
        data=bytearray()
        def emit(word,cells):
            check(batch.width(word)<=16*cells,'Overfull invitation text')
            raw=h(batch.pack(word,cells)['encoded'])
            marks.extend(lo+len(data)+j for j,v in enumerate(raw)if 0x50<=v<=0x5f)
            data.extend(raw)
        for n in group:
            start=lo+len(data)
            a,end=NATIVE[n]
            for line in LINES[n]:
                first,last=(0x3c0000+i for i in POSITIONS[line])
                data.extend(cart[a:first])
                positions[line]=lo+len(data)
                if line in LABELS:
                    emit(LABELS[line],9)
                    if line in UPPER:
                        data.append(0x24)
                else:
                    if line==54773:
                        data.append(0x24)
                    for p,page in enumerate(PAGES[line]):
                        if p:
                            data.extend(h('4f40'))
                        for i,word in enumerate(page):
                            if i:
                                data.append(0x24)
                            emit(word,5 if n==0x938 else 9 if n==0x954 else 13)
                        data.append(0x2c)
                a=last
            data.extend(cart[a:end])
            stop=lo+len(data)
            check(stop<hi,'Overfull invitation script')
            events[n]=(start,stop)
            edits.append((g.home.slot(n),g.engine.event_direct.SLOT.pack(start&65535,0x55,stop&65535)))
            data.append(0)
        bits=bytearray((len(data)+7)//8)
        for pc in marks:
            if lo<=pc<hi:
                bits[(pc-lo)//8]|=1<<(pc%8)
        edits.extend([(lo,bytes(data)),(bitmap(lo,hi)[0],bytes(bits))])
    return dict(edits=sorted(edits),events=events,marks=marks,positions=positions)


def build(cart):
    return g.yew.join(cart,cart,event(cart)['edits'])


SHA='9e02f5c76366b7f9040abbd4d0634363d14c7a5ad8e1d975f9d3e5301d41ef87'
