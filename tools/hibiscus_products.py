"""Government workshop completion notices on Marigold. No change to the item reader."""
from contextlib import closing
from . import hibiscus_development as d,hibiscus_products_run as run,marigold as base
from .remaster import check

r,q,h,g,batch=d.r,d.q,d.h,d.g,d.batch
ROOT=run.ROOT
PARENT='363577c1988ae314657fc542d9f4868ea94f1c284018f1bddf5cec9308f3e4e8'
RECORDS=(53655,53680)
PREFIX='You have completed'
SPECIAL={'weapon':5,'armor':4}
SITES=((0x90c,'weapon',0x4d72d8,0x4d7750),(0x90d,'armor',0x4db050,0x4db4f0))


def source(cart):
    stock=r.rom_bytes()
    _,titles=d.source(cart)
    raw={n:cart[a:b]for n,_,a,b in g.sfc.event_ranges(stock)if n in (0x90c,0x90d)}
    check(cart[0x3c5865:0x3c58dd]==stock[0x3c5865:0x3c58dd],'Changed completion scripts')
    with closing(d.old.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for i,line in enumerate(RECORDS):
            ja,en=map(d.old.json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(line,)).fetchone())
            check(ja==['*item $00','が','*newline','完成しました！','*pause']and
                  en==[PREFIX,'*newline','*item $00','!','*pause'],'Different completion text')
            check(raw[0x90c+i][5:14]==bytes((0x41,16,0xcc+i,0xf4,0x45,16,255,46,46))and
                  raw[0x90c+i][30:44]==h('3a00b824222c21145c6e5c60ea2c'),'Changed title')
    names=d.inv.candidates(stock)
    check(names[5]=='Faerie Stone'and names[4]=='Depetrifier','Changed unassigned item names')
    titles.update({5:(names[5],3),4:(names[4],4)})
    return raw,titles


def event(cart):
    check(r.sha(cart)==PARENT,'Expected Marigold')
    origin=q.p.read()
    free=q.free(origin)
    native,labels=source(cart)
    events,marks,edits,waits,visits={},[],[],{},{}
    for n,kind,start,stop in SITES:
        check(any(a<=start<stop<=b for a,b in free)and cart[start:stop]==origin[start:stop],'Occupied area')
        check(not any(cart[g.home.slot(n):g.home.slot(n)+5]),'Occupied completion slot')
        raw=native[n]
        data=bytearray(raw[:30])
        def pc():
            return start+len(data)
        def emit(text):
            packed=h(batch.pack(text,14)['encoded'])
            check(sum(v<128 for v in packed)<14,'Unexpected wrap')
            for i,v in enumerate(packed):
                if 0x50<=v<=0x5f:
                    marks.append(pc()+i)
            data.extend(packed)
        def jump():
            data.extend(h('4e00'))
            return len(data)
        def land(offset):
            check(0<len(data)-offset<=255,'Invalid 4E count')
            data[offset-1]=len(data)-offset
        emit(PREFIX)
        data.append(0x24)
        # EF10 holds the stock address of the pending item. Each native 45
        # tests that byte without altering the assignment. Matches use a
        # forward 4E to the selected label. Mismatches skip two bytes.
        ids=(*d.run.SERIES[kind],SPECIAL[kind])
        # Every jump fits one nonzero byte, even when the labels exceed 255
        # bytes in total. All routes rejoin before the original 2C pause.
        pending=[]
        for i in range(0,len(ids),5):
            group=ids[i:i+5]
            addresses={}
            for item in group:
                data.extend((0x45,0x10,item))
                addresses[item]=jump()
            more=jump()
            for item in group:
                land(addresses[item])
                visits[item]=pc()
                emit(labels[item][0]+'!')
                if item!=group[-1]:
                    pending.append(jump())
            for addr in pending:
                land(addr)
            pending=[jump()]
            land(more)
        data.extend(h('3a00'))
        emit('!')
        land(pending[0])
        waits[kind]=pc()
        data.extend(raw[43:])
        events[n]=(start,pc())
        edits.append((g.home.slot(n),g.engine.event_direct.SLOT.pack(start&65535,0x4d,pc()&65535)))
        data.append(0)
        check(pc()<=stop,'Overflow '+hex(pc()))
        bits=bytearray((len(data)+7)//8)
        for at in marks:
            if start<=at<pc():
                bits[(at-start)//8]|=1<<(at%8)
        edits.extend([(start,bytes(data)),(q.TABLE+(start-q.FIRST)//8,bytes(bits))])
    check(not any(a-8<=pc<a+len(raw)+8 for pc in q.references(cart)for a,raw in edits),'Conflict with long address')
    info=dict(positions=visits,labels=labels,waits=waits,marks=sorted(marks),events=events,edits=sorted(edits))
    q.validate_layer(origin,cart,info)
    return info


def build(cart):
    return q.yew.join(cart,cart,event(cart)['edits'])


SHA='bd3274a2583934b24ce442f93df77f047b6d09dbc9903cd7f13a714807503094'
