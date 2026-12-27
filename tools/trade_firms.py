"""Company names shared by the acquisition grid, accounts and negotiations."""
from contextlib import closing
import re
import sqlite3
from . import polyanthus_cart as base,checkpoint,teak_trade,batch,latin,name_entry,event_direct
from .remaster import check
r=base.r
ROOT=r.WORK/'trade-firms'
LOCAL={10:'Vanguard Hotel',23:'Yarmouth Pharmacy',37:'Mahzoz Silk',43:'Lobsters',
       54:'Ache Immigration',59:'Faerie',120:'Cave Temple',147:'Snowman Company',188:'Loanne Silk'}
TERMS={69:'Archlord Tower',70:'Divine Order',107:'Business Closer'}
PLACES={'ゲッシア':'Gessiah'}


def source(cart):
    chunk=cart[0x3d3e40:0x3d495a]
    check(r.sha(chunk)=='4e15872e219cd53078c6de0518b39d6f52198839255583fab86cb739d62bad9c','Company source')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        names=list(db.execute("""select slot,raw,decoded,s.ja,s.en from slots n left join strings s
            on s.category=n.category and s.id=n.slot+1 where n.category='companies' order by slot"""))
        places=dict(db.execute("select ja,en from strings where category='places' and en is not null"))
        places.update(PLACES)
        check(len(names)==203 and b''.join(row[1]for row in names)==chunk,'Company slots')
        out={}
        for i,raw,jp,ja,en in names:
            check(ja is None or jp==ja,'Company name pair')
            if en:
                origin='Steam company '+str(i+1)
            elif i in TERMS:
                en=TERMS[i]
                check(db.execute("select 1 from strings where ja=? and en=?",(jp,en)).fetchone(),'Steam term')
                origin='Steam term'
            elif i in LOCAL:
                en=LOCAL[i]
                origin='SFC draft'
            else:
                m=re.fullmatch(r'(.+?)([０-９]+)',jp)
                check(m and m[1]in places,'Unknown placeholder '+jp)
                en=places[m[1]]+' '+str(int(m[2]))
                origin='Numbered slot'
            check(batch.width(en)+12<=128,'Company too wide '+en)
            out[i]=(jp,en,origin)
        return out


SYSTEM={4:1086,5:1100,6:990,7:1094,8:1090,9:1091,10:1092,11:1093,12:1095,
        16:952,18:955,54:940,58:954,295:941,296:942,298:1012,301:944,302:1010,303:1011,304:1016,308:1312,309:1020,310:1019,
        311:1018,312:1017,315:1005}
EXTRA={17:'Funds /',297:'Assets / Rank ',299:'Operates in ',300:' towns.',62:'Day 1',316:'Assets/Rank ',375:'Description 20',398:'Salt'}


def messages(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows={i:(a,raw,jp) for i,a,raw,jp in db.execute(
            "select slot,offset,raw,decoded from descriptions where section='business'")}
        check(len(rows)==536,'Business directory')
        for i,(a,raw,jp) in rows.items():
            start=0x3d7800+i*2
            u,v=[int.from_bytes(cart[x:x+2],'little') for x in (start,start+2)]
            check(0x3d7d00+u==a and raw==cart[a:0x3d7d00+v],'Business record')
        out={}
        def get(i,category,k):
            ja,en=db.execute('select ja,en from strings where category=? and id=?',(category,k)).fetchone()
            check(en and (category=='system' or ja==rows[i][2] or i in (363,406,409,425,431,438,440)),'Message '+str(i))
            if i==5:
                en=en.rstrip(': ')
            if i==296:
                en+=' '
            if i==58:
                en=' '+en
            if i in (301,302,303):
                en=(' ' if i!=301 else '')+en+(' ' if i==301 else '')
            if i==315:
                en+=': '
            out[i]=(rows[i][2],en,category+' '+str(k))
        for i,k in SYSTEM.items():
            get(i,'system',k)
        for i in range(355,386):
            if i!=375:
                get(i,'trade_routes',i-355 or 31)
        for i in range(387,447):
            if rows[i][1] and i!=398:
                get(i,'industries',i-386)
        for i,label in EXTRA.items():
            out[i]=(rows[i][2],label,'SFC or composite')
    return out


def glyphs():
    font=bytearray(16*len(batch.FONT))
    for char,i in batch.CODES.items():
        ink,step=latin.letter(char,batch.FONT)
        check(step<=9 and step==batch.WIDTHS[i],'Business font')
        for x,y in ink:
            font[i*16+y]|=128>>x
    return bytes(font)


def encoded(name):
    return bytes([batch.width(name)-1])+bytes(batch.CODES[c] for c in name)+b'\xff'


def towns(cart):
    towns=cart[0x2f23a4:0x2f26e4:32]
    check(len(set(towns))==26 and max(towns)==72,'Trade places')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows={i:(raw,jp,name)for i,raw,jp,name in db.execute(
            "select slot,raw,decoded,unity_en from slots where category='places'")}
    out={}
    for i in towns:
        raw,jp,name=rows[i]
        a=0x3d1dc0+10*i
        check(raw==cart[a:a+10] and batch.width(name)<96,'Trade town')
        out[i]=(jp,name,'Steam place')
    return out


def layout(cart):
    names=source(cart)
    code=name_entry.assemble('trade_labels')
    check(len(code)<=0x600,'Labels code')
    parts={0x1b00:code,0x2380:bytes(batch.WIDTHS),0x2d00:glyphs()}
    waits=[0,0,0,0,1150,0,260,8750,8740,7050,9120,8550,9530]
    parts[0x2410]=b''.join(n.to_bytes(2,'little')for n in waits)
    parts[0x24a0]=encoded(' town.')
    parts[0xbd00]=name_entry.assemble('teak_president',defines=['COMPANY','SUFFIX','BID'])
    table=bytearray()
    gaps=[(0x2660,0x2c00),(0x3470,0x39a0),(0x39e0,0x3e90),(0x4610,0x4a20)]
    for _,name,_ in names.values():
        data=encoded(name)
        ptr=checkpoint.fit(gaps,len(data))
        table+=ptr.to_bytes(2,'little')
        parts[ptr]=data
    parts[0x1800]=bytes(table)
    directory=bytearray(536*2)
    gaps.extend([(0x4a40,0x4d30),(0x4d60,0x5020),(0x5270,0x5430),(0x5460,0x57f0)])
    cache={}
    for i,(_,name,_) in messages(cart).items():
        if name not in cache:
            data=encoded(name)
            ptr=checkpoint.fit(gaps,len(data))
            cache[name]=ptr
            parts[ptr]=data
        directory[2*i:2*i+2]=cache[name].to_bytes(2,'little')
    parts[0x6240]=bytes(directory)
    towns_table=bytearray(73*2)
    gaps.extend([(0x5810,0x5c40)])
    for i,(_,name,_) in towns(cart).items():
        data=encoded(name)
        addr=checkpoint.fit(gaps,len(data))
        towns_table[i*2:i*2+2]=addr.to_bytes(2,'little')
        parts[addr]=data
    parts[0x19a0]=bytes(towns_table)
    return parts


def guarded(cart,parts):
    raw=r.rom_bytes()
    used=bytearray(65536)
    for lo,bank,hi in event_direct.SLOT.iter_unpack(cart[0x410000:0x413c00]):
        if bank==0x6c:
            used[lo:hi or 65536]=b'\1'*((hi or 65536)-lo)
    for image in (raw,cart):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..)\x6c)',image,re.S):
            p=int.from_bytes(m[1],'little')
            a,b=max(p-8,0),min(p+9,65536)
            used[a:b]=b'\1'*(b-a)
    for a,data in sorted(parts.items()):
        b=a+len(data)
        check((0x1800<=a<b<=0xa000 or 0xbd00<=a<b<=0xbf00) and not any(used[a:b]),f'Unsafe business allocation {a:04X}')
        used[a:b]=b'\1'*(b-a)
        old=raw[0x2c0000+a:0x2c0000+b]
        check(cart[0x6c0000+a:0x6c0000+b]==old,'Occupied mirror')
        yield 0x6c0000+a,old,data


def changes(cart):
    check(r.sha(cart)==base.SHA,'Business parent')
    # Move the quarter prefix before its number and remove the Japanese
    # classifier between the live town count and the plural noun.
    q=bytes.fromhex('ad4ef5a200009b20c701a90200a2000a20343ca9360020a83a')
    return [(0x43b03,bytes.fromhex('0b01'),bytes.fromhex('1801')),
            (0x47c28,bytes.fromhex('a90004a2'),bytes.fromhex('5ca0206c')),
            (0x47b42,bytes.fromhex('a900f3a2'),bytes.fromhex('5c00bd6c')),
            (0x47de0,q,q[-6:]+q[:-6]),
            (0x4c416,bytes.fromhex('a9350020a83a'),b'\xea'*6),
            (0x4c30f,bytes.fromhex('a9370020a83a'),b'\xea'*6),
            (0x4c34a,bytes.fromhex('c507'),bytes.fromhex('ae07')),
            (0x4a6f1,bytes.fromhex('a9370020a83a'),bytes.fromhex('eaeaeaeaeaea')),
            (0x43aa8,bytes.fromhex('0aaa38bf'),bytes.fromhex('5c00206c')),(0x439fb,bytes.fromhex('851c861e'),bytes.fromhex('5c001b6c')),*guarded(cart,layout(cart))]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def capture(cart,mode='normal'):
    folder=ROOT/r.sha(cart)[:8]/mode
    teak_trade.capture(folder,cart,script='trade_firms.lua',
                       extra={'RS_FIRMS':mode,'RS_TRADE_SCRIPT':str(r.TEST/'business.lua')})
