"""Katarina, Monika and Mikhail at the throne in Loanne."""
from contextlib import closing
import json
import re
import sqlite3
from . import yew,name_entry,salsify_check as prior
from .remaster import check

p=prior.p
r,h,s=p.r,p.h,p.s
ROOT=r.WORK/'mallow-throne'
PARENT=prior.SHA
RECORDS=[53587,53601,53624,53626]
NATIVE={0x909:(0x3c57aa,0x3c57c8),0x90a:(0x3c57c8,0x3c5826),0x90b:(0x3c5826,0x3c5865)}
START,STOP=0x53aa00,0x53ad00
AREAS=((START,STOP,'b1d343bc1175e5ece0c3419d3a114c86c116560b867c5c4ab9b95f7c0d254859'),
       (0x6ac300,0x6ac340,'ee9ac5f9ac8a923ff122ce1ddc266121e0cb9518e985592f47e9e602e39c0154'))
REACTION=("@'s throne...","It's so...majestic.")
PRAYER=(('This throne carries','with it a heavy burden.'),('From Ferdinand','to his descendants'),
        ('and eventually my father...','please lend my brother your strength.'))
CHOICES=("No. I've work to do.","I'll take a break.")


def parent():
    base=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Salsify')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (?,?,?,?) order by line',RECORDS).fetchall()
        rev=s.c.t.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        names=db.execute("select slot,raw,unity_en from slots where category='characters' and slot in (5,252) order by slot").fetchall()
    check(names==[(i,base[0x3d1480+i*8:0x3d1488+i*8],name)for i,name in [(5,'Mikhail'),(252,'Brother')]],'Wrong titles')
    check([n for n,_,_ in rows]==RECORDS,'Missing throne record')
    rev.update({'責':h('23aa'),'任':h('2373'),'与':h('220a')})
    spans=((0x57b0,0x57c0),(0x57cd,0x5826),(0x5836,0x5841),(0x5842,0x584a))
    expected=[[' '.join(REACTION)],[' '.join(PRAYER[0]+PRAYER[1]),''.join(PRAYER[2])],*[ [x]for x in CHOICES]]
    for (n,j,e),(lo,hi),words in zip(rows,spans,expected):
        jp=s.c.t.sfc.symbols([x for x in json.loads(j)if not x.startswith(';')])
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in jp)
        if n==53587:
            # The SFC waits at script end after a final actor command.
            check(raw.endswith(h('2c')),'Missing reaction pause')
            raw=raw[:-1]
        if n==53601:
            check(raw.count(h('e72c24'))==1,'Wrong prayer boundary')
            raw=raw.replace(h('e72c24'),h('2c'))
        text=''.join({'*NPCname $05':'@','*newline':' '}.get(x,x)for x in json.loads(e))
        check(base[0x3c0000+lo:0x3c0000+hi]==raw and [v.strip()for v in text.split('*pause')if v.strip()]==words,
              'Wrong throne line '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(r.sha(base[0x3c57aa:0x3c5865])=='cffa66b99d49708ce0c0903c509d63640829ac441b82b10440dda9aa95ceff49',
          'Wrong native throne')
    check(r.sha(base[0x5d1000:0x5d1034])=='14c1f375ed182fa212b845164bc082a1f5d62c0f3490a22a41f047b0b3192851'and
          r.sha(base[p.TABLE:p.TABLE+0x2ec])=='31beac7283bdebdd696b0c9ceabcf8c2b386db9cc0c034858df5ad49c27f2dc2',
          'Different ordinary marker reader')
    check(r.sha(base[0x5d3000:0x5d3180])=='58dabec99332027ad81722e0db133c9c4d0364f533691313dcdd67e08a087158'
          and base[0x5d3030:0x5d3034]==bytes(4)and
          r.sha(base[0x67a200:0x67a24c])=='328f8b0a2fbabbfedf2a54fedfe42dd67188f1f3f2133707d5075d0a18a9975f',
          'Changed upper dispatch')
    for key,(lo,hi)in NATIVE.items():
        at=s.c.t.c.home.slot(key)
        check(base[at:at+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Occupied event')
    check(not any(base[p.TABLE+(START-p.LOW)//8:p.TABLE+(p.HIGH-p.LOW)//8]),'Occupied marker')
    for lo,hi,digest in AREAS:
        check(r.sha(base[lo:hi])==digest and base[lo:hi]==base[lo-0x400000:hi-0x400000]==
              stock[lo-0x400000:hi-0x400000],'Occupied throne area')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d\x6a]))',base,re.S):
        check(all(not lo<=int.from_bytes(match[1],'little')<hi for lo,hi,_ in (*AREAS,(0x5d3030,0x5d3034,None))),
              'Occupied throne reference')
    for n in range(3072):
        a,bank,z=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check(all((bank<<16|z)<lo or (bank<<16|a)>=hi for lo,hi,_ in AREAS),'Event overlap')


def event(base):
    guard(base)
    source(base)
    code=name_entry.assemble('mallow_throne')
    check(len(code)<=64,'Throne reader overflow')
    edits=[(0x5d1006,h('00aa')),(0x5d3004,h('2b')),(0x5d3030,h('5c00c36a')),(0x6ac300,code)]
    events,marks={},[]
    def pc():
        return start+len(data)
    def block(blob):
        check(pc()+len(blob)<stop,'Throne overflow')
        marks.append(pc())
        data.extend(blob)
    def draw(line):
        count=(s.a.batch.width(line)+15)//16
        check(count<=limit,'Long throne line '+line)
        for blob in s.a.cartridge.encode_blocks(line,count,s.a.batch.FONT,limit=limit):
            block(blob)
    def finish(k):
        events[k]=(start,pc())
        edits.extend([(s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start%65536,0x53,pc()%65536)),
                      (start,bytes(data)+b'\0')])
    start,stop=START,STOP
    data=bytearray(base[0x3c57aa:0x3c57b0])
    limit=8
    def reaction(line):
        # Skipping a single space keeps the original step back on frame 136351.
        data.extend(h('4e0150'))
        draw(line)
    p.c.c.draw_name(data,REACTION[0],5,limit,reaction,block,names=p.c.NAMES)
    for row in REACTION[1:]:
        data.append(0x24)
        draw(row)
    data.extend(base[0x3c57c0:0x3c57c8])
    check(pc()<stop,'Name reaction overflow')
    finish(0x909)
    start=pc()+1
    data=bytearray(base[0x3c57c8:0x3c57cd])
    limit=14
    for i,page in enumerate(PRAYER):
        if i:
            data.extend(h('2c24'))
        draw(page[0])
        data.append(0x24)
        draw(page[1])
    finish(0x90a)
    start=pc()+1
    data=bytearray(base[0x3c5826:0x3c5836])
    limit=8
    for i,line in enumerate(CHOICES):
        if i:
            data.extend(h('2426'))
        data.append(0x50)
        draw(line)
    data.extend(base[0x3c584a:0x3c5865])
    check(pc()<stop,'Menu overflow')
    finish(0x90b)
    bits=bytearray((STOP-START)//8)
    for address in marks:
        bits[(address-START)//8]|=1<<(address%8)
    edits.append((p.TABLE+(START-p.LOW)//8,bytes(bits)))
    return dict(edits=edits,events=events,marks=marks)


def build(base):
    return yew.join(base,base,event(base)['edits'])
