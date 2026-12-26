"""Seven port menus on the return from Pidona’s ferry destinations."""
import json
import sqlite3
from contextlib import closing
from . import delphinium as parent, pidona_port as fares
from .remaster import check

r,h,f,p=parent.r,parent.town.h,parent.town.f,parent.town.p
ROOT=r.WORK/'verbascum'
FIRST,STOP=0x7523b8,0x752a30
EVENTS={0:0x708,2:0x724,3:0x62b,4:0x71f,5:0x5a0,6:0x610,7:0x684}
LINES={0:(46704,46709,46713),2:(78546,78551,78555),3:(79048,79053,79057),4:(63356,63361,63365),
       5:(81041,81046,81050),6:(78345,78350,78354),7:(38728,38735,38739)}
LABELS={0:'liport0',2:'wiport0',3:'yaport0',4:'phport0',5:'zwport0',6:'vanpor0',7:'grport0'}
ASK={0:'Hopping on?',2:'Boarding?',3:'Getting on?',4:'Hopping on?',5:"You gettin' on or not?",
     6:'Getting on?',7:'You getting on?'}
CHOICES={i:((['To Myules.']if i==5 else[])+['To Pidona.']+(['To Ache.']if i==7 else[])+['Leave.'])for i in EVENTS}


def source(cart):
    stock=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        table={i:list(db.execute('select line,ja_cells,en_cells from messages where label=? order by line',(tag,)))
               for i,tag in LABELS.items()}
        names={n:(addr,raw,en)for n,addr,raw,en in db.execute(
            "select slot,offset,raw,unity_en from slots where category='places' and slot in (0,9)")}
    check([names[i][2]for i in (0,9)]==['Pidona','Myules']and
          all(cart[a:a+10]==raw for a,raw,_ in names.values()),'Changed fixed destination')
    rev.update({'*place $00':h('3b00'),'*place $09':h('3b09'),'へ':h('9e')})
    ranges={n:(a,b)for n,_,a,b in f.sfc.event_ranges(stock)if n in EVENTS.values()}
    tails={}
    for i,n in EVENTS.items():
        lo,hi=ranges[n]
        check(cart[lo:hi]==stock[lo:hi],'Changed port script')
        check(tuple(l for l,j,e in table[i])==LINES[i]+{5:(81055,),7:(38742,)}.get(i,()),'Port lines')
        words=''.join(x for _,j,e in table[i]for x in json.loads(e))
        words=words.replace('*place $00','Pidona').replace('*place $09','Myules')
        check(words==ASK[i]+'*pause'+'*newline'.join(CHOICES[i]),'Different English')
        native=[b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([k for k in json.loads(j)
                 if k and not k.startswith(';')]))for _,j,e in table[i]]
        prefix=h('4d')+native[0]+h('2825')+(h('04c4')if i==7 else b'')+b''.join(h('26')+x for x in native[1:])
        check(stock[lo:hi].startswith(prefix+h('272a2a2f')),'Japanese mismatch '+str(i))
        tails[i]=stock[lo+len(prefix):hi]
    return tails


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Delphinium')
    tails=source(cart)
    check((FIRST,STOP)in p.free(parent.f.n.read())and
          cart[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],'Occupied port storage')
    data=bytearray()
    edits,events,marks,paths,waits=[],{},[],{},{}
    def pc():
        return FIRST+len(data)
    def text(s):
        length=(f.batch.width(s)+15)//16
        for block in parent.f.a.cartridge.encode_blocks(s,length,f.batch.FONT,limit=8):
            paths[i].append(pc())
            marks.append(pc())
            data.extend(block)
        return length
    for i,n in EVENTS.items():
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Existing port')
        start=pc()
        paths[i]=[]
        data.append(0x4d)
        steps=text(ASK[i])
        data.extend(h('4e0150')*max(0,5-steps))
        q=pc()
        data.extend(h('2c2825'))
        if i==7:
            data.extend(h('04c4'))
        for j,label in enumerate(CHOICES[i]):
            if j:
                data.append(0x24)
            data.append(0x26)
            text(label)
        data.extend(h('4e0150')*(6 if i==5 else 3))
        waits[i]=(q,pc())
        data.extend(tails[i])
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Port overflow')
    offset=p.LOW+(FIRST-0x750000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[offset:offset+len(bits)]==bytes(len(bits)),'Used lower bitmap')
    edits.extend([(offset,bytes(bits)),(FIRST,bytes(data))])
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
