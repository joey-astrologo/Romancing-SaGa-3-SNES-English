"""Translate the military proposals, their choices and the tactics/formation research results."""
from contextlib import closing
import json
import sqlite3
from . import hibiscus_policy as policy,hibiscus_policy_join as council
from .remaster import check

q,g,r,batch,h=policy.q,policy.g,policy.r,policy.batch,bytes.fromhex
ROOT=r.WORK/'hibiscus/military'
PARENT=council.SHA
START,STOP=0x4d88b8,0x4d93d0
PRICE='・Cost: 50,000 aurums'
PROPOSALS={
    0x91c:(54082,('Send soldiers to defend','the castle outpost.'),54089,'Deploy.',"Don't deploy."),
    0x91d:(54120,('Hire a band of mercenaries','for the next battle.',''),54130,'Hire.','Not now.'),
    0x91e:(54166,('Study new tactics and formations.',''),54174,'・Begin R&D.','・Not now.'),
}
DISABLED=54385
INSUFFICIENT='Insufficient funds!'
END='Test its efficacy in your next battle.'
AWARDS={
    0x920:(54222,'Echo Btm.'),0x921:(54233,'Echo Ctr.'),0x922:(54244,'Echo Top.'),0x923:(54255,'Three Wave.'),
    0x925:(54275,'Info Leak L2.'),0x926:(54289,'Decoy.'),0x927:(54303,'Info Leak L1.'),
    0x929:(54323,'Perfidy.'),0x92a:(54337,'Info Leak L3.'),0x92b:(54351,"Smoke 'Em."),
    0x92d:(54371,'Info Leak L4.'),0x92e:(54385,'Info Leak L5.'),0x92f:(54399,'Trebuchet.'),
}
RECORDS=sorted([*[i for a,b,c,*_ in PROPOSALS.values()for i in (a,c,c+2)],
                *[i for i,_ in AWARDS.values()if i!=DISABLED],54730])
CODES=sorted([*PROPOSALS,*AWARDS,0x930,0x936])


def first(n):
    return ('Developed formation: 'if n<=0x923 else 'Developed tactic: ')+AWARDS[n][1]


def parent():
    return council.redbud.council()


def native(base):
    stock=r.rom_bytes()
    check(base[0x3c5b01:0x3c6282]==stock[0x3c5b01:0x3c6282],'Different Military code')
    check(all(base[g.home.slot(i):g.home.slot(i)+5]==bytes(5)for i in CODES),'Occupied Military slot')
    return {n:base[a:b]for n,_,a,b in g.sfc.event_ranges(stock)if n in CODES}


def check_sources(raw):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(k):s for k,s in db.execute('select code,glyph from glyphs')})
        rev.update({s:h(k)for s,k in {**policy.prev.EXTRA,'試':'22c4','央':'22a2','偽':'238c',
                                      '旗':'2336','煙':'23bf'}.items()})
        read=set()
        def words(num,english):
            if num==DISABLED:
                query='select label,command,ja,en from events where line between 54385 and 54388 order by line'
                label,commands,ja,en=zip(*db.execute(query))
                gates=[v for v, in db.execute("select command from events where line in (54378,54381,54383) and label=';mili332' order by line")]
                check(gates==[';set2Byte $00#E3FA',';checkBit $<fcalc1>$02',';setBit $<fcalc0>$82'],
                      'Different inactive unlock logic')
                check(set(label)=={';mili332'}and set(commands)=={';'},'Changed inactive L5 block')
            else:
                ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(num,)).fetchone())
            check([s for s in en if s]==english,'Changed Steam source '+str(num))
            read.add(num)
            return b''.join(g.sfc.control(c)or rev[c]for c in g.sfc.symbols(ja))
        for n,(line,rows,yes_number,yes,no)in PROPOSALS.items():
            text=' '.join(filter(None,rows))
            source=words(line,[text]+['*newline']*(1 if n==0x91c else 2)+[PRICE])
            # The original auto-wraps at the last column of the line above the cost.
            if n!=0x91d:
                source=source.replace(h('24ec8b'),h('ec8b'))
            buttons=words(yes_number,[yes,'*newline'])+b'\x26'+words(yes_number+2,[no])
            check(raw[n].startswith(h('4f40')+source+h('3c11022424242526')+buttons+h('272a1e102f4e02093548010450c300004f324e020936')),
                  'Different original confirmation or price')
        for n,(line,name)in AWARDS.items():
            jp=words(line,[first(n),'*newline',END,'*pause'])
            if n==0x92b:
                # Japanese SFC spells the same army tactic 煙りぜめ instead of 煙ぜめ.
                check(jp.startswith(h('23bfc071')),'Changed smoke spelling')
                jp=jp[:2]+b'\x77'+jp[2:]
            check(raw[n].endswith(h('320930'))and
                  (raw[n].split(h('4f40'))[1][:-3]+raw[0x930]).startswith(jp),'Changed award '+hex(n))
        check(raw[0x92e].startswith(h('4100e3fa4f3b00024f45021034b102092735b0824f40'))and
              db.execute("select * from strings where category='army_orders' and en='Info Leak L5'").fetchall()==
              [('army_orders',42,'情報操作Ｌ５','Info Leak L5')],'Changed L5 award')
        check(raw[0x936]==words(54730,[INSUFFICIENT])+h('2b2032090f'),'Wrong insufficient response')
        check(read==set(RECORDS)|{DISABLED},'Missing research source')


def event(base):
    check(r.sha(base)==PARENT,'Expected Redbud policy trial')
    raw=native(base)
    check_sources(raw)
    origin=q.p.read()
    check(any(a<=START<STOP<=b for a,b in q.free(origin))and
          base[START:STOP]==r.rom_bytes()[START-0x400000:STOP-0x400000],'Occupied army space')
    data,marks,events,edits,positions=bytearray(),[],{},[],{}
    def pc():
        return START+len(data)
    def pad(count):
        for _ in range(count):
            marks.append(pc())
            data.extend(h('5080'))
    def emit(text,slots=14):
        if not text:
            return
        if slots==6 and text.startswith('・'):
            packed=b''.join(g.blocks(text[1:]))
        else:
            packed=h(batch.pack(text,slots)['encoded'])
        if text=='funds!':
            # Final cell consists solely of the exclamation mark's empty bearing.
            check(batch.decode(packed[:-2])==(batch.latin.compose(text,batch.FONT)[0],2),'Clipped price notice')
            packed=packed[:-2]
        check(sum(x<128 for x in packed)<slots,'Unexpected auto-wrap')
        marks.extend(pc()+i for i,v in enumerate(packed)if 0x50<=v<=0x5f)
        data.extend(packed)
    for n in CODES:
        start=pc()
        original=raw[n]
        if n in PROPOSALS:
            line,rows,num,yes,no=PROPOSALS[n]
            data.extend(h('4f40'))
            spacing={0x91c:(0,0,3),0x91d:(0,0,9,5),0x91e:(0,2,5)}[n]
            for i,row in enumerate(rows):
                emit(row)
                pad(spacing[i])
                data.append(0x24)
            emit('・ '+PRICE[1:])
            pad(spacing[-1])
            data.extend(h('3c11022424242526'))
            emit(yes,6)
            data.extend(h('2426'))
            emit(no,6)
            positions[n]=pc()
            data.extend(original[original.index(h('272a1e')):])
        elif n in AWARDS:
            data.extend(original[:original.index(h('4f40'))+2])
            emit(first(n))
            # Match the native award length despite auto-wrap. Put the shared
            # sentence before the original transfer, then keep 930's pause and
            # state updates intact. Place any 14th blank after the last word.
            count={0x920:3,0x921:3,0x922:3,0x923:0,0x925:3,0x926:4,0x927:3,
                   0x929:4,0x92a:3,0x92b:2,0x92d:3,0x92e:3,0x92f:2}[n]
            pad(max(0,count-1))
            data.append(0x24)
            emit(END)
            pad(min(1,count))
            data.extend(h('320930'))
        elif n==0x930:
            positions[n]=pc()
            data.extend(original[original.index(h('2c37da')):])
        else:
            # The original appends directly to the price. Use a newline
            # and two complete word blocks to preserve its seven text ticks.
            data.append(0x24)
            for word in INSUFFICIENT.split():
                emit(word)
            data.extend(h('2b2032090f'))
        events[n]=(start,pc())
        edits.append((g.home.slot(n),g.engine.event_direct.SLOT.pack(start&65535,0x4d,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Military overflow')
    map_start=q.TABLE+(START-q.FIRST)//8
    size=(len(data)+7)//8
    bits=bytearray(size)
    for pos in marks:
        bits[(pos-START)//8]|=1<<(pos%8)
    check(not any(base[map_start:map_start+size]),'Different army marker area')
    edits.extend([(START,bytes(data)),(map_start,bytes(bits))])
    info=dict(events=events,marks=marks,positions=positions,edits=sorted(edits))
    check(q.validate_layer(origin,base,info)==len(data),'Unverified army script')
    return info


def build(base):
    return q.yew.join(base,base,event(base)['edits'])


SHA='03a994bdd0db0e1aadb28fdd72556092ea1208f537c4ac4fb145fd8e42e48c31'
