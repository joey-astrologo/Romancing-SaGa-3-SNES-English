"""Crisis invitations and the two tax-refusal triggers on the Verbena image."""
from contextlib import closing
from . import hibiscus_military as old,hibiscus_threats_run as run
from .remaster import check

v,g,r,q,h,batch=run.verbena,old.g,old.r,old.q,old.h,old.batch
PARENT='613cb6295109b94597b9e955bdbdde18b4bf6309d13cb7ca70dc55864a0dc150'
ROOT=run.ROOT
NATIVE={0x915:(0x5af3,0x5b01),0x959:(0x6ce6,0x6d3f),0x95b:(0x6d64,0x6e60),
        0x95c:(0x6e60,0x6f3e),0x95d:(0x6f3e,0x6fcf),0x95e:(0x6fcf,0x7039)}
AREAS=((0x4dddc0,0x4de388,(0x95b,0x95d)),(0x4de770,0x4deb58,(0x95c,0x915)),
       (0x4deb80,0x4deef0,(0x959,0x95e)))
AT={0x915:((53910,0x5af3),),0x959:((55721,0x6cf3),(55729,0x6d1b)),
    0x95b:((55766,0x6d74),(55775,0x6d8e),(55794,0x6e01),(55800,0x6e1c),(55802,0x6e2b)),
    0x95c:((55833,0x6e70),(55847,0x6ea2),(55861,0x6ee2),(55867,0x6efc),(55869,0x6f0b)),
    0x95d:((55900,0x6f4e),(55910,0x6f8c),(55912,0x6f9c)),
    0x95e:((55946,0x6fe6),(55956,0x7015),(55958,0x7020))}
RECORDS=sorted(i for rows in AT.values()for i,_ in rows)
PAGES={
    53910:(('We cannot levy','more taxes on','the people.'),),
    55721:(('Milord, a horde of monsters','approaches from Mt. Taftan!'),),
    55729:(('If Buné wishes to fight,',),("then it's a fight we'll",'give her! Charge!')),
    55766:(("Milord, we've received word from",'the Pappenheim Mercenaries!'),),
    55775:(('To His Lordship,','the marquis of Loanne:',
            'Your Excellency, my troops are','unpaid and unwilling to march.'),
           ('Please provide me 100,000 aurums','that I might pay my men to go to war.'),
           ('I cannot guarantee what will','happen should you refuse.')),
    55794:(("So he's demanding 100,000 aurums?",'This is extortion!'),),
    55833:(('Milord, a man named Edwin is','marching an army towards Loanne.','He has sent this letter.'),),
    55847:(('I am Edwin, the younger brother of','Baron Godwin. All his former holdings','are rightfully mine.'),
           ('Bequeath to me his lands and','possessions forthwith.')),
    55861:(('Ludicrous!','Godwin had no such brother!'),),
    55900:(('Milord, bandits slither about','the northern forest like snakes.'),
           ('As their numbers grow, so too does','the danger to the citizens of Loanne.')),
    55946:(('Milord, the monsters of the Abyss','are readying for a final battle','after losing the gate.'),),
}
BUTTONS={55800:'Pay the demand.',55802:'Prepare for battle.',55867:'Settle with 100,000 aurums.',
         55869:'Fend them off.',55910:'Settle with 100,000 aurums.',55912:'Fend them off.',
         55956:'Rally to me!',55958:'Hold on.'}
TOP=(55800,55867,55910,55956)
PAD={55800:3,55802:3,55869:1,55912:2,55956:3,55958:4}
NAMES={'*NPCname $3B':('characters',59,'Pappenheim','4a3b'),
       '*NPCname $56':('characters',86,'Edwin','4a56'),'*place $08':('places',8,'Loanne','ac82e598')}


def source(base):
    stock=r.rom_bytes()
    with closing(old.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(b):s for b,s in db.execute('select code,glyph from glyphs')})
        rev.update({s:h(b)for s,b in {**old.policy.prev.EXTRA,'悟':'23a7','領':'23ca','害':'22a8'}.items()})
        for key,(category,slot,name,raw)in NAMES.items():
            at,data,label=db.execute('select offset,raw,unity_en from slots where category=? and slot=?',
                                     (category,slot)).fetchone()
            check(label==name and base[at:at+len(data)]==data==stock[at:at+len(data)],'Different name '+key)
            rev[key]=h(raw)
        sizes={}
        for group in AT.values():
            for line,addr in group:
                j,e=map(old.json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(line,)).fetchone())
                raw=b''.join(g.sfc.control(t)or rev[t]for t in g.sfc.symbols(j))
                if line==55766:
                    raw=raw.replace(h('4a3b24'),h('4a3b'))
                a=0x3c0000+addr
                check(base[a:a+len(raw)]==raw,'Different Japanese '+str(line))
                sizes[line]=len(raw)
                if line in BUTTONS:
                    check(e==[BUTTONS[line]]+(['*newline']if line in TOP else []),'Different option '+str(line))
                    continue
                s=''.join(e).replace('*newline',' ')
                for key,(_,_,name,_)in NAMES.items():
                    s=s.replace(key,name)
                text=s.split('*pause')
                check(not text.pop().strip()and [t.strip()for t in text]==[' '.join(p)for p in PAGES[line]],
                      'Different Steam page '+str(line))
        return sizes


def event(base):
    check(r.sha(base)==PARENT,'Expected Verbena')
    origin=q.p.read()
    free=q.free(origin)
    stock=r.rom_bytes()
    spans={n:(a-0x3c0000,b-0x3c0000)for n,_,a,b in g.sfc.event_ranges(stock)if n in NATIVE}
    check(spans==NATIVE and base[0x3c5af3:0x3c5b01]==stock[0x3c5af3:0x3c5b01]and
          base[0x3c6b3e:0x3c709e]==stock[0x3c6b3e:0x3c709e],'Changed crisis logic')
    sizes=source(base)
    marks,edits,events,positions=[],[],{},{}
    for start,end,group in AREAS:
        check(any(a<=start<end<=b for a,b in free)and base[start:end]==origin[start:end],'Occupied area')
        data=bytearray()
        def pc():
            return start+len(data)
        def emit(row,columns,pad=0):
            text=h(batch.pack(row,columns)['encoded'])+h('5080')*pad
            check(sum(c<128 for c in text)<columns,'Unexpected wrap '+row)
            marks.extend(pc()+i for i,v in enumerate(text)if 0x50<=v<=0x5f)
            data.extend(text)
        for n in group:
            check(not any(base[g.home.slot(n):g.home.slot(n)+5]),'Occupied crisis slot')
            first=pc()
            a,b=NATIVE[n]
            for line,at in AT[n]:
                data.extend(base[0x3c0000+a:0x3c0000+at])
                positions[line]=pc()
                cols=6 if n==0x915 else 9 if n==0x95e and line in BUTTONS or line==55729 else 14
                if line in BUTTONS:
                    emit(BUTTONS[line],cols,PAD.get(line,0))
                    if line in TOP:
                        data.append(0x24)
                else:
                    if line==53910:
                        data.append(0x24)
                    for idx,rows in enumerate(PAGES[line]):
                        if idx:
                            data.extend(b'\x24'if line==55729 else h('4f40'))
                        for k,row in enumerate(rows):
                            if k:
                                data.append(0x24)
                            emit(row,cols)
                        data.append(0x2c)
                    if line in (55794,55861):
                        data.append(0x24)
                a=at+sizes[line]
            data.extend(base[0x3c0000+a:0x3c0000+b])
            events[n]=(first,pc())
            edits.append((g.home.slot(n),g.engine.event_direct.SLOT.pack(first&65535,0x4d,pc()&65535)))
            data.append(0)
        check(pc()<=end,'Overflow '+hex(pc()))
        bits=bytearray((len(data)+7)//8)
        for at in marks:
            if start<=at<pc():
                bits[(at-start)//8]|=1<<(at%8)
        edits.extend([(start,bytes(data)),(q.TABLE+(start-q.FIRST)//8,bytes(bits))])
    check(not any(a-8<=pc<a+len(raw)+8 for pc in q.references(base)for a,raw in edits),'Conflict with long address')
    info=dict(positions=positions,marks=marks,events=events,edits=sorted(edits))
    q.validate_layer(origin,base,info)
    return info


def build(base):
    return q.yew.join(base,base,event(base)['edits'])


SHA='d6152df1e538646d0207382770910a9f0782ce785342b50b0f96786f5efc0a57'
