"""Domestic policy tiers, diplomatic targets and aid amounts via the Quince reader."""
import json
import sqlite3
from contextlib import closing
from . import hibiscus_help as prev, quince as q
from .remaster import check

g,r,h,batch=prev.g,prev.r,prev.hexbytes,prev.batch
ROOT=r.WORK/'hibiscus/policy'
PARENT='4c36eec3fc8471981a527ba56d72945331a9101adf4696eb508e51c65e4a9dcc'
FIRST=0x4d8248
STOP=0x4d93d0
NATIVE={0x93b:(0x6336,0x6370),0x93c:(0x6370,0x63aa),0x93d:(0x63aa,0x6419),
        0x944:(0x6530,0x6611),0x945:(0x6611,0x66f2),0x946:(0x66f2,0x67d5),
        0x947:(0x67d5,0x6820),0x949:(0x6855,0x68a6),0x94b:(0x68db,0x692f),0x94f:(0x69f2,0x6a2d)}
GROUPS={
    0x93b:((54813,0x633e,'・Quit'),),0x93c:((54839,0x6378,'・Quit'),),
    0x93d:((54868,0x63bb,'・Rock-Bottom'),(54876,0x63d1,'・Special Sale'),(54884,0x63e6,'・Retail Price'),
           (54892,0x63fc,'・Pricy'),(54900,0x6411,'・Outrageous')),
    0x944:((55052,0x6574,'Justerm'),(55056,0x6580,'Stanley'),(55060,0x658c,'Lance'),
           (55062,0x6591,'・Quit'),(55080,0x65ba,'・Quit')),
    0x945:((55140,0x6655,'Vanguard'),(55144,0x6661,'Yarmouth'),(55148,0x666c,'Faros'),
           (55150,0x6672,'・Quit'),(55168,0x669b,'・Quit')),
    0x946:((55228,0x6736,'Zweig'),(55232,0x6742,'Pidona'),(55236,0x674c,'Divine Order'),
           (55238,0x6755,'・Quit'),(55256,0x677e,'・Quit')),
    0x947:((55300,0x67e6,'・100,000'),(55308,0x67fe,'・200,000'),(55316,0x6816,'・300,000')),
    0x949:((55352,0x6866,'・1 million'),(55360,0x6880,'・2 million'),(55368,0x689a,'・3 million')),
    0x94b:((55404,0x68ec,'・10 million'),(55412,0x6907,'・20 million'),(55420,0x6922,'・30 million')),
}
HELP=('Send a diplomat to improve political ties.','Increases national prestige.','Select how much to donate.')
TOWNS=tuple(x[0]for i in range(0x944,0x947)for x in GROUPS[i][:3])
QUITS=tuple(x[0]for values in GROUPS.values()for x in values if x[2]=='・Quit')
AUTO=(55052,55404,55412,55420)
# Restore empty cells removed by shorter place names and amounts.
# In the third list Divine Order borrows one cell from Zweig.
PAD={55056:2,55060:1,55140:1,55148:2,55228:2,55352:1,55360:1,55368:1,55080:1,55168:1,55256:1}
LABELS={n:label for values in GROUPS.values()for n,_,label in values}
RECORDS=sorted([*LABELS,55500])


def parent():
    return q.build(q.p.read())


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(b):s for b,s in db.execute('select code,glyph from glyphs')})
        rev.update({s:h(b)for s,b in {**prev.EXTRA,'激':'22f2'}.items()})
        def words(line,addr,english):
            j,e=db.execute('select ja_cells,en_cells from messages where line=?',(line,)).fetchone()
            ja=json.loads(j)
            check(json.loads(e)==english,'Wrong Steam wording '+str(line))
            if line in AUTO:
                check(ja.pop()=='*newline','Missing auto wrap')
            raw=b''.join(g.sfc.control(c)or rev[c]for c in g.sfc.symbols(ja))
            check(cart[addr:addr+len(raw)]==raw,'Different Japanese '+str(line))
            return len(raw)
        lengths={}
        for k,values in GROUPS.items():
            for n,at,label in values:
                lengths[n]=words(n,0x3c0000+at,[label]+([]if n in QUITS else ['*newline']))
        lengths[55500]=words(55500,0x3c69f5,[HELP[0],'*newline',HELP[1],'*newline',HELP[2]])
        return lengths


def guard(base):
    check(r.sha(base)==PARENT,'Wrong Quince trial')
    original=q.p.read()
    check((FIRST,STOP)in q.free(original),'Unavailable policy space')
    for a,data in q.reader(original):
        check(base[a:a+len(data)]==data,'Different Quince reader')
    stock=r.rom_bytes()
    check(base[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied policy space')
    check(base[0x3c6336:0x3c6a2d]==stock[0x3c6336:0x3c6a2d],'Changed native policy handlers')
    ptrs=list(g.sfc.pointers(stock))
    for n,(lo,hi)in NATIVE.items():
        check(base[g.home.slot(n):g.home.slot(n)+5]==bytes(5),'Changed policy slot')
        check((ptrs[n-1][3],ptrs[n][3])==(0x3c0000+lo,0x3c0000+hi),'Changed event bounds')


def row(n,label):
    if n in TOWNS:
        data=h(batch.pack(label,6)['encoded'])
    else:
        data=b''.join(g.blocks(label[1:]))
    data+=h('5080')*PAD.get(n,0)
    cells=sum(v<128 for v in data)
    check(0<cells<=6,'Choice overflow')
    if n in AUTO:
        data+=h('5080')*(6-cells)
    elif n not in QUITS:
        check(cells<6,'Unexpected wrap')
        data+=b'\x24'
    return data


def event(base):
    guard(base)
    sizes=source(base)
    data,edits,marks,events,positions=bytearray(),[],[],{},{}
    def pc():
        return FIRST+len(data)
    def emit(raw):
        marks.extend(pc()+i for i,v in enumerate(raw)if 0x50<=v<=0x5f)
        data.extend(raw)
    for k,(lo,hi)in NATIVE.items():
        start=pc()
        if k==0x94f:
            data.extend(base[0x3c69f2:0x3c69f5])
            positions[55500]=pc()
            for i,word in enumerate(HELP):
                raw=h(batch.pack(word,14)['encoded'])
                cells=sum(v<128 for v in raw)
                check(cells<=14 and (cells==14)==(i==0),'Changed diplomatic wrap')
                emit(raw)
                if i>0:
                    emit(h('5080')*(3-i))
                if i==1:
                    data.append(0x24)
            lo=0x69f5+sizes[55500]
        else:
            for n,at,label in GROUPS[k]:
                check(lo<at and base[0x3c0000+at-1]==0x26,'Different option token')
                data.extend(base[0x3c0000+lo:0x3c0000+at])
                raw=row(n,label)
                if n in TOWNS:
                    # A flag suppresses exactly this option and its line break.
                    check(data[-6]==0x34 and data[-3:]==bytes((0x4e,1+sizes[n],0x26)),'Different town gate')
                    data[-2]=len(raw)+1
                positions[n]=pc()
                emit(raw)
                lo=at+sizes[n]
        data.extend(base[0x3c0000+lo:0x3c0000+hi])
        events[k]=(start,pc())
        edits.append((g.home.slot(k),g.engine.event_direct.SLOT.pack(start&65535,0x4d,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Diplomacy overflow')
    bits=bytearray((len(data)+7)//8)
    for at in marks:
        bits[(at-FIRST)//8]|=1<<(at%8)
    start=q.TABLE+(FIRST-q.FIRST)//8
    check(not any(base[start:start+len(bits)]),'Occupied policy markers')
    edits.extend([(FIRST,bytes(data)),(start,bytes(bits))])
    return dict(edits=sorted(edits),events=events,marks=marks,positions=positions)


def build(base):
    return q.yew.join(base,base,event(base)['edits'])


SHA='a6160d53055cb2e62748deb213843675901872a31d49bea8da3454bcef75e37f'
