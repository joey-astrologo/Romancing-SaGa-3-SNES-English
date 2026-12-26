"""Loanne's adjacent bedroom doors, the call for Shadow and his two reports."""
from contextlib import closing
import json
import re
import sqlite3
from . import hibiscus_shadow_run as run, hibiscus_products as old,name_entry
from .remaster import check

j,r,ROOT=run.j,run.r,run.ROOT
q,g,h,batch=old.q,old.g,old.h,old.batch
PARENT='9853717c9d95d653ca85a65142bf2e5c5d9223257cdebb2430dd2fdebde5e23c'
CODE=0x6b0a30
HOOK=0x6b0967
AREAS=((0x4d6710,0x4d6a60,(0x455,)),(0x4d9d58,0x4da018,(0x452,0x453,0x454)),(0x4da030,0x4da2f8,(0x456,)))
GATES={0x452:0x3b1ee0,0x453:0x3b1f58}
PAGES={
    52477:(('Maybe I should','take a break.'),),
    52481:(('Take a break.',),),52483:(('Not now.',),),
    52536:(('Call for Shadow.',),),52539:(('Do nothing.',),),
    52555:(('Shadow, are you there?',),),
    52568:(("I've got something to",'take care of outside','the castle.'),('Cover for me',"while I'm gone.")),
    52578:(('Understood, Milord!',),),
    52603:(("We've discovered the identities",'of those who interfered with','our training exercises.'),
           ('They were members of','the Ryblov Army.')),
    52612:(('Then that thuggish Ludwig','must be behind this.'),),
    52620:(('No, I do not believe Sir Ludwig','is involved in the matter.'),),
    52626:(('So the Ryblov Army is acting','on its own?'),('Bah. Without Ludwig they are','naught but headless chickens.'),
           ('There must be more than','meets the eye. Go and see','what more you can learn.')),
    52657:(('Milord, we have discovered',"that Buné's lair lies atop Mt. Taftan!" ),),
    52664:(('Expertly done!',),),
}
RECORDS=tuple(PAGES)
LINES={0x452:RECORDS[:3],0x453:RECORDS[3:5],0x454:RECORDS[5:8],0x455:RECORDS[8:12],0x456:RECORDS[12:]}
STARTS=(0x1ee6,0x1ef1,0x1ef5,0x1f60,0x1f68,0x1f7c,0x1fa4,0x1fc8,0x1ff1,0x201e,0x2035,0x2054,0x20b2,0x20cf)


def source(cart):
    stock=r.rom_bytes()
    check(cart[0x3b1ed2:0x3b20f0]==stock[0x3b1ed2:0x3b20f0],'Changed bedroom events')
    bounds={n:(a,b)for n,_,a,b in g.sfc.event_ranges(stock)if n in LINES}
    check(cart[0x3829b8:0x3829c0]==h('1000045204531003')and cart[0x3829ce:0x3829d8]==h('0055000b250055002228'),
          'Changed map 04D doors')
    sizes={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'一':h('e5'),'背':h('231d'),'独':h('231e')})
        for line,offset in zip(RECORDS,STARTS):
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(line,)).fetchone())
            text=''.join(en).replace('*newline',' ').split('*pause')
            check([v.strip()for v in text if v.strip()]==[' '.join(row)for row in PAGES[line]],'Wrong Steam '+str(line))
            raw=b''.join(g.sfc.control(c)or rev[c]for c in g.sfc.symbols(ja))
            if line==52657:
                check(raw.endswith(b'\x2c'),'Missing automatic transition')
                raw=raw[:-1]
            at=0x3b0000+offset
            check(cart[at:at+len(raw)]==raw,'Wrong Japanese '+str(line))
            sizes[line]=(at,len(raw))
    return bounds,sizes


def scripts(cart):
    check(r.sha(cart)==PARENT,'Expected Jonquil')
    origin=q.p.read()
    bounds,sizes=source(cart)
    free=q.free(origin)
    edits,events,marks,positions=[],{},[],{}
    for first,stop,numbers in AREAS:
        check(any(a<=first<stop<=b for a,b in free)and cart[first:stop]==origin[first:stop],'Occupied area')
        data=bytearray()
        def pc():
            return first+len(data)
        def emit(text,cols,pad=0):
            raw=(h(batch.pack(text,cols)['encoded'])if text else b'')+h('5080')*pad
            check(sum(v<128 for v in raw)<cols,'Auto-wrap '+text)
            marks.extend(pc()+i for i,v in enumerate(raw)if 0x50<=v<=0x5f)
            data.extend(raw)
        for n in numbers:
            check(not any(cart[g.home.slot(n):g.home.slot(n)+5]),'Existing bedroom override')
            start=pc()
            prev,end=bounds[n]
            for line in LINES[n]:
                at,size=sizes[line]
                raw=cart[prev:at]
                if line==52477:
                    check(raw.endswith(h('4d4f2428')),'Different rest window')
                    raw=raw[:-4]+raw[-3:]
                if line==52657:
                    check(raw.endswith(h('4d29')),'Different report window')
                    raw=raw[:-2]+raw[-1:]
                if line==52578:
                    check(raw.endswith(h('3c0402a64f300604')),'Changed reply')
                    raw=raw[:-5]+h('a34f300604')
                data.extend(raw)
                positions[line]=[]
                cols=14 if n in (0x452,0x455,0x456)else 9
                for page,rows in enumerate(PAGES[line]):
                    if page:
                        data.extend(h('2c24')if line==52626 and page==1 else h('2c4f40'))
                    if line in (52555,52578):
                        data.append(0x24)
                    positions[line].append(pc())
                    for index,text in enumerate(rows):
                        if index:
                            data.append(0x24)
                        emit(text,cols)
                if line in (52477,52481,52536):
                    data.append(0x24)
                if line in (52555,52568,52578,52612,52620,52664):
                    data.append(0x2c)
                if line==52626:
                    data.append(0x2c)
                    # Replace the last three automatic Japanese glyphs by
                    # three blank cells after the completed manual order.
                    emit('',14,pad=3)
                prev=at+size
            data.extend(cart[prev:end])
            events[n]=(start,pc())
            edits.append((g.home.slot(n),g.engine.event_direct.SLOT.pack(start&65535,0x4d,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Overflow '+hex(pc()))
        bits=bytearray((len(data)+7)//8)
        for pos in marks:
            if first<=pos<pc():
                bits[(pos-first)//8]|=1<<(pos%8)
        edits.extend([(first,bytes(data)),(q.TABLE+(first-q.FIRST)//8,bytes(bits))])
    check(not any(a-8<=pc<a+len(raw)+8 for pc in q.references(cart)for a,raw in edits),'Script conflict')
    info=dict(edits=sorted(edits),marks=marks,positions=positions,events=events)
    q.validate_layer(origin,cart,info)
    return info


def event(cart):
    info=scripts(cart)
    stock=r.rom_bytes()
    check(cart[HOOK:HOOK+4]==h('5c8c1cc0')and j.gate.native_calls(cart)==tuple(sorted((*j.gate.CALLERS,
          *(0x3c0000+row[0]-1 for row in j.gate.event(j.gate.s.read())['rows'].values())))),'Different gate chain')
    check(cart[CODE:0x6b0ac0]==cart[CODE-0x400000:0x2b0ac0]==stock[CODE-0x400000:0x2b0ac0],'Gate storage')
    check(not re.search(rb'[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf][\x30-\xbf]\x0a\x6b',cart),'Gate reference')
    for n in range(3072):
        lo,b,hi=g.engine.event_direct.SLOT.unpack_from(cart,g.home.slot(n))
        check(b!=0x6b or hi<0xa30 or lo>=0xac0,'Reader conflict')
    edits=[(at,raw)for at,raw in info['edits']if at not in {g.home.slot(n)for n in GATES}]
    code=name_entry.assemble('hibiscus_shadow')
    check(len(code)<=144 and code.endswith(h('5c8c1cc0')),'Bad door guard')
    rows,redirected={},{}
    bounds,_=source(cart)
    for n,at in GATES.items():
        before,limit=bounds[n]
        start,end=info['events'].pop(n)
        redirected[n]=start,end
        pos=start+at-before
        check(cart[at:at+2]==h('4b00')and
              any(a<=pos<a+len(raw)and raw[start-a:pos-a+2]==cart[before:at+2]for a,raw in edits),'Unexpected gate')
        rows[n]=(at+1&65535,limit&65535,n,pos&65535,end&65535,0,0)
        for i,z in enumerate((pos,end),1):
            key=((0xaaa0 if n==0x452 else 0xbbb0)+i).to_bytes(2,'little')
            check(code.count(key)==1,'Missing door operand')
            code=code.replace(key,(z&65535).to_bytes(2,'little'))
        edits.append((at,h('4f5c')))
    edits.extend([(HOOK,h('5c300a6b')),(CODE,code)])
    info.update(edits=sorted(edits),rows=rows,redirected=redirected,fallback=CODE+len(code)-4)
    return info


def build(cart):
    return q.yew.join(cart,cart,event(cart)['edits'])


SHA='89120c9b62e7b15c14b4ee2f4da847398cd5748c53c969483c0f2afa2fe1ce17'
PAIR=ROOT/'final'


def replay(root=PAIR):
    from . import hibiscus_policy_run,hibiscus_shadow_probe
    control=j.read()
    image=build(control)
    check(r.sha(image)==SHA,'Changed bedroom image')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    with run.ThreadPoolExecutor(2)as pool:
        battle=pool.submit(j.fight.fight,root/'fight',image)
        hibiscus_shadow_probe.record(root/'guard',image)
        hibiscus_policy_run.markers(root,image)
        battle.result()
    run.capture_all(root,image,control=control)
    run.taps(root,control,image)
