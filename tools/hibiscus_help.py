"""The three government Help entries on the Lobelia cartridge."""
import re
import sqlite3
import json
from contextlib import closing
from . import gardenia as g, hibiscus as h, hibiscus_join, kalmia, lobelia
from .remaster import check

r,hexbytes,batch=g.r,g.h,g.batch
PARENT=hibiscus_join.SHA
ROOT=h.ROOT/'help'
FIRST=0x55ea90
END=0x55eeb0
BITS=kalmia.TABLE+(FIRST-kalmia.FIRST)//8
RECORDS={0x951:55516,0x952:55530,0x953:55547}
NATIVE={0x951:(0x3c6a32,0x3c6a7e),0x952:(0x3c6a7e,0x3c6ad7),0x953:(0x3c6ad7,0x3c6b21)}
CALLS={0x910:0x951,0x916:0x952,0x937:0x953,0x939:0x953,0x93a:0x953}
EXTRA={**g.EXTRA,**h.EXTRA,'倉':'232f','庫':'2330','一':'e5','展':'231c'}
# Reflow only inside the English pause boundaries.
PAGES={
    0x951:(('Military Affairs improve battle prowess.',
            'Domestic Affairs increase quality of life',
            'and bolster industry.'),
           ('Gain prestige through Diplomacy.',
            'Use Taxes to collect revenue',
            'from the populace.')),
    0x952:(('Mercenaries and new tactics can give',
            'you the advantage in combat.'),
           ('Development takes time.',
            'Completed weapons and armor',
            'are kept in the storeroom.')),
    0x953:(("Social policy affects the community's",
            'happiness, while industry expands',
            'trade and increases tax revenue.'),
           ('Higher taxes increase',
            "the nation's wealth.")),
}


def callers():
    from . import event_rebuild
    seen=[]
    for entry in event_rebuild.extract(r.rom_bytes(),extended=True):
        for opcode,args,_ in entry.get('ops',()):
            if opcode in (-1,-2) and args and args[0] in NATIVE:
                seen.append((int(entry['id'],16),opcode,args[0]))
    check(seen==[(k,-1,t)for k,t in CALLS.items()],'Unexpected Help caller')
    return seen


def source(image):
    ptrs=list(g.sfc.pointers(r.rom_bytes()))
    check({k:(ptrs[k-1][3],ptrs[k][3])for k in RECORDS}==NATIVE,'Different Help pointers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({hexbytes(b):c for b,c in db.execute('select code,glyph from glyphs')})
        rev.update({c:hexbytes(b)for c,b in EXTRA.items()})
        for k,n in RECORDS.items():
            cells=db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone()
            ja,en=[json.loads(c)for c in cells]
            # Steam added a line break before 外交 and both breaks of Domestic Help.
            if k==0x951:
                check(ja[3]=='*newline' and ja[4].startswith('外交'),'Wrong main layout')
                del ja[3]
            elif k==0x953:
                check(ja[1]==ja[3]=='*newline','Wrong domestic layout')
                ja=[c for c in ja if c!='*newline']
            data=b''.join(g.sfc.control(x)or rev[x]for x in g.sfc.symbols(ja))
            a,b=NATIVE[k]
            check(image[a:b]==hexbytes('4f40')+data+hexbytes('090f320910'),'Different Help text or exit')
            check(ja.count('*pause')==1+(k==0x952),'Changed SFC pauses')
            first,second=[' '.join(page)for page in PAGES[k]]
            check([s for s in en if s]==[first,'*pause',*(['*newline',second]if k==0x952 else [' '+second]),'*pause'],
                  'Different Steam words or pauses '+str(n))
            check(all(len(page)<=4 and all(batch.width(v)<=224 for v in page) for page in PAGES[k]),
                  'Overfull Help page')


def guard(base):
    check(r.sha(base)==PARENT,'Expected verified Lobelia')
    stock=r.rom_bytes()
    check(base[FIRST:END]==base[FIRST-0x400000:END-0x400000]==stock[FIRST-0x400000:END-0x400000],
          'Occupied Help region')
    check(base[0x67a1f0:0x67a1f8]==hexbytes('bf00a06c5c1f5841')and base[0x67a21b]==0xd4
          and base[0x67a50a:0x67a50c]==hexbytes('3efc'),'Changed marker reader')
    limit=BITS+(END-FIRST)//8
    check(not any(base[BITS:limit]),'Occupied Help markers')
    for cart in (base,stock):
        for hit in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x55\x6c]))',cart,re.S):
            pos=int.from_bytes(hit[1],'little')
            check(not(FIRST<=pos<END or BITS<=pos<limit),'Long reference to Help storage')
    for k in range(3072):
        a,bank,z=g.engine.event_direct.SLOT.unpack_from(base,g.home.slot(k))
        check(bank!=0x55 or z<FIRST&65535 or a>=END&65535,'Occupied Help slots')
        if k in NATIVE:
            lo,hi=NATIVE[k]
            check(a==bank==z==0 and base[lo:hi]==stock[lo:hi],'Different original Help script')
        if k in CALLS:
            check(bank==0x53 and hexbytes(f'{CALLS[k]:04x}') in base[0x530000+a:0x530000+z],
                  'Changed calling menu')


def event(base):
    guard(base)
    source(base)
    data,bits,marks,events,edits,pauses=bytearray(),bytearray((END-FIRST)//8),[],{},[],{}
    for k,pages in PAGES.items():
        start=FIRST+len(data)
        pauses[k]=[]
        for page in pages:
            data.extend(hexbytes('4f40'))
            cells=0
            for i,line in enumerate(page):
                # A full row advances automatically in the ordinary window.
                if i and cells<14:
                    data.append(0x24)
                raw=hexbytes(batch.pack(line,14)['encoded'])
                cells=sum(v<128 for v in raw)
                marks.extend(FIRST+len(data)+j for j,v in enumerate(raw)if 0x50<=v<=0x5f)
                data.extend(raw)
            pauses[k].append(FIRST+len(data))
            data.append(0x2c)
        data.extend(base[NATIVE[k][1]-5:NATIVE[k][1]])
        stop=FIRST+len(data)
        check(stop<END,'Overfilled Help slots')
        events[k]=(start,stop)
        edits.append((g.home.slot(k),g.engine.event_direct.SLOT.pack(start&65535,0x55,stop&65535)))
        data.append(0)
    for pos in marks:
        bits[(pos-FIRST)//8]|=1<<(pos%8)
    edits.extend([(FIRST,bytes(data)),(BITS,bytes(bits[:(len(data)+7)//8]))])
    return dict(edits=sorted(edits),marks=marks,events=events,pauses=pauses)


def build(base):
    return g.yew.join(base,base,event(base)['edits'])


SHA='3c09240cd1dcc61fbbf1ab041f6a6a125ccc33bcb7e1ad6084a0064752d514d2'
