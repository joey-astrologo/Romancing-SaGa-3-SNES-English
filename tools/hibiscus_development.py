"""Loanne's two item proposals, preserving the original order of tests and writes."""
import re
from contextlib import closing
from . import hibiscus_military as old,hibiscus_development_run as run,inventory_english as inv,redbud
from .remaster import check

ROOT=run.ROOT
g,r,q,h,batch=old.g,old.r,old.q,old.h,old.batch
PARENT='27adfedeb9eee76e651d4f5af7762e00f39e1125faea7ad51a0fad7a2f9f24c0'
WINDOWS=((0x4da310,0x4dab58,(0x931,0x933,0x934)),(0x4dab70,0x4db018,(0x932,)))
GROUP={0x931:'weapon',0x933:'armor'}
COMMANDS=('・Develop.','・Not now.')
RECORDS=(54421,54430,54432,54557,54566,54568)


def source(base):
    stock=r.rom_bytes()
    check(base[0x3c5ff0:0x3c626d]==stock[0x3c5ff0:0x3c626d],'Different proposal code')
    raw={n:base[a:b]for n,_,a,b in g.sfc.event_ranges(stock)if 0x931<=n<=0x934}
    with closing(old.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({s:h(k)for s,k in {**old.policy.prev.EXTRA,'開':'20b9','発':'20c8'}.items()})
        def decode(n,want):
            a,b=db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone()
            check(old.json.loads(b)==want,'Different development line '+str(n))
            return b''.join(h('3a00')if c=='*item $00'else g.sfc.control(c)or rev[c]
                            for c in g.sfc.symbols(old.json.loads(a)))
        for n,i in ((0x931,54421),(0x933,54557)):
            text=decode(i,['*newline','Develop ','*item $00','*newline',old.PRICE])
            buttons=decode(i+9,[COMMANDS[0],'*newline'])+b'\x26'+decode(i+11,[COMMANDS[1]])
            check(raw[n][6:].startswith(h('4f40')+text+h('3c11022424242526')+buttons+h('272a1e102f')),
                  'Different development body')
        slots=dict(db.execute("select slot,raw from slots where category='items'"))
    names=inv.candidates(stock)
    def length(item):
        data=slots[item].rstrip(b'\x50')
        chars=re.findall(rb'[\x20-\x23].|[\x50-\xff]',data,re.S)
        check(b''.join(chars)==data,'Unknown stock item spelling')
        return len(chars)
    return raw,{item:(names[item],length(item))for ids in run.SERIES.values()for item in ids}


def event(base):
    check(r.sha(base)==PARENT,'Expected Redbud')
    origin=q.p.read()
    raw,labels=source(base)
    free=q.free(origin)
    events,marks,edits,positions,assignments={},[],[],{},{}
    for start,stop,indices in WINDOWS:
        check(any(a<=start<stop<=b for a,b in free)and base[start:stop]==origin[start:stop],'Occupied allocation')
        data=bytearray()
        def pc():
            return start+len(data)
        def emit(text,*,pad=0,button=False):
            packed=b''.join(g.blocks(text[1:]))if button else h(batch.pack(text,14)['encoded'])if text else b''
            packed+=h('5080')*pad
            check(0<=pad and sum(c<128 for c in packed)<(6 if button else 14),'Bad fit or extra break')
            marks.extend(pc()+i for i,v in enumerate(packed)if 0x50<=v<=0x5f)
            data.extend(packed)
        def proposal(n):
            # Keep pointer setup, the original selector call and all input,
            # payment, item, industry and return commands.
            data.extend(raw[n][:6])
            data.append(0x24)
            emit('・ '+old.PRICE[1:],pad=5)
            data.extend(h('3c11022424242526'))
            emit(COMMANDS[0],button=True)
            data.extend(h('2426'))
            emit(COMMANDS[1],button=True)
            positions[n]=pc()
            data.extend(raw[n][raw[n].index(h('272a1e')):])
        def selector(n):
            # Each native 4E 04 skips a three-byte write and one-byte return.
            # Increase only this count to include the text of the selected item.
            stock=raw[n]
            found=list(re.finditer(rb'\x40\x00(.)',stock,re.S))
            check(tuple(x[1][0]for x in found)==run.SERIES[GROUP[n-1]],'Changed development order')
            skips=[]
            pos=0
            for idx,row in enumerate(found):
                item=row[1][0]
                prefix=stock[pos:row.start()]
                last=idx==len(found)-1
                if not last:
                    check(prefix.endswith(h('4e04'))and stock[row.end()]==0x2e,'Different item branch')
                    data.extend(prefix)
                    offset=len(data)-1
                else:
                    check(row.end()==len(stock)and prefix.endswith(h('2e2e')),'Changed terminal gate')
                    for test in prefix.split(h('2e2e'))[:-1]:
                        check(len(test)==3 and test[0]==0x34,'Unexpected early return')
                        data.extend(test)
                        data.extend(h('4e00'))
                        skips.append(len(data)-1)
                assignments[item]=pc()
                data.extend(row[0])
                data.extend(h('4f40'))
                word,cells=labels[item]
                title='Develop '+word
                # The native name, lookup, grammar and choices give us
                # len(name)+11 draws for this row. The last assignment originally
                # returned at the script end and now needs one explicit return.
                emit('',pad=cells+11-int(last)-(batch.width(title)+15)//16)
                data.append(0x24)
                emit(title)
                data.append(0x2e)
                if not last:
                    data[offset]=len(data)-offset-1
                pos=row.end()+1
            # No item was assigned. Preserve the stock lookup for the live
            # register without treating it as one of the known products.
            for offset in skips:
                data[offset]=len(data)-offset-1
            data.extend(h('4f40'))
            emit('',pad=5)
            data.append(0x24)
            emit('Develop ')
            data.extend(h('3a002e'))
        for n in indices:
            check(base[g.home.slot(n):g.home.slot(n)+5]==bytes(5),'Occupied development slot')
            lo=pc()
            (proposal if n in GROUP else selector)(n)
            events[n]=(lo,pc())
            edits.append((g.home.slot(n),g.engine.event_direct.SLOT.pack(lo&65535,0x4d,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Development overflow '+hex(pc()))
        bits=bytearray((len(data)+7)//8)
        for mark in marks:
            if start<=mark<pc():
                bits[(mark-start)//8]|=1<<(mark%8)
        edits.extend([(start,bytes(data)),(q.TABLE+(start-q.FIRST)//8,bytes(bits))])
    check(not any(at-8<=pc<at+len(raw)+8 for pc in q.references(base)for at,raw in edits),
          'Long reference near proposed development data')
    info=dict(events=events,marks=marks,edits=sorted(edits),positions=positions,assignments=assignments,labels=labels)
    q.validate_layer(origin,base,info)
    return info


def build(base):
    return q.yew.join(base,base,event(base)['edits'])


SHA='1b334894fa58cfc5542a980a090acf879619bc4b21c89c2f9c364ce35148222c'
