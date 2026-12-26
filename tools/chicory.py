"""Julian's decision and the shared Princess Guard interview."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import yew,chicory_run as run
from .remaster import check

s=run.s
r,h=s.r,s.h
NATIVE={0xb60:(0x3cd324,0x3cd48b),0xb61:(0x3cd48b,0x3cd58a),0xb73:(0x3cd850,0x3cd866),
        0xb5a:(0x3cd01b,0x3cd0dc),0xb68:(0x3cd673,0x3cd683),0xb6e:(0x3cd79d,0x3cd7ed),
        0xb6f:(0x3cd7ed,0x3cd80c),0xb71:(0x3cd834,0x3cd83f),0xb72:(0x3cd83f,0x3cd850)}
REGIONS={0xb60:(0x53cc48,0x53ce00,'4b7513298c31bdae6681238346ff0e3e99c4f0d952700daf024135ae898aae81'),
         0xb61:(0x53fb30,0x53fc78,'2b15143ad9b5f18f28654fad17efd3b721cef66e7a0daa8cdbef9370ae603cc6'),
         0xb73:(0x53f068,0x53f0d8,'3dac8bff20a716794d4bcc89937d52637f42752321d2d138e30b026cf890c6b3'),
         0xb5a:(0x53ce98,0x53d000,'ac1fbe4642a521c3cf9b382e7774b4273e42c930d5a7dc5e3f7a7541ddd933ca'),
         0xb68:(0x53f750,0x53f820,'a9c1981e3bd0f2df965ee7a303bac8575d05ed92b745776393d91fd07da9d0d5'),
         0xb6e:(0x53e508,0x53e620,'6e27cd7b221625b3b2d51f80586386d1b1c8ed9491874d59185110f94a49434f'),
         0xb6f:(0x53f2a0,0x53f3f0,'571b37dc0e87d96998b27c6bd18f121998ca917417cedc558ba329b4622100bb'),
         0xb71:(0x53e298,0x53e2e8,'34ec207193041295d8c029b20883d44650fa7f08bb9b54ae15bc0b26ae6bb228'),
         0xb72:(0x53f3f8,0x53f438,'e734b8509e66c8a0db92035e6feed3f61067a9c0932b4a304ec76ae09da37a0b')}
RANGES={72155:(0xd04b,0xd054),72188:(0xd081,0xd088),72190:(0xd089,0xd094),
        72206:(0xd0a4,0xd0ad),72208:(0xd0ae,0xd0b4),72542:(0xd3ce,0xd3d9),72723:(0xd554,0xd55f),
        72841:(0xd673,0xd683),
        72953:(0xd79d,0xd7ed),72972:(0xd7ed,0xd80c),73007:(0xd834,0xd83f),73013:(0xd83f,0xd850),73022:(0xd850,0xd863)}
PAGES={72155:(("Please enter,","Sir @."),),
       72188:(("My pleasure.",),),72190:(("I'm not cut out for it.",),),
       72206:(("You can rely on me.",),),72208:(("I'm sorry.",),),
       72542:(('Understood.',),),72723:(('Understood.',),),
       72841:(("Sir @.","I know I'll feel safer","under your care."),),
       72953:(("Thank you for joining me here today.",),
              ("I summoned you to ask you to","join the new Princess Guard","that will serve and protect","@.")),
       72972:(("You were highly recommended by both","@ and Khalid."),("Of course, the choice is yours to make.",)),
       73007:(("Um, good afternoon.",),),73013:(("Wh-why me?",),),
       73022:(("That's...","I couldn't possibly..."),)}
ACTORS={72155:0,72841:0,72953:6,72972:6}
NAMES={0:'Julian',4:'Khalid',6:'Monika'}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in ('+
                        ','.join('?'for n in RANGES)+') order by line',list(RANGES)).fetchall()
        rev=s.c.t.sfc.reverse({h(x):v for x,v in db.execute('select code,glyph from glyphs')})
        names=db.execute("select slot,raw,unity_en from slots where category='characters' and slot in (0,4,6) order by slot").fetchall()
    check(names==[(i,base[0x3d1480+i*8:0x3d1488+i*8],v)for i,v in NAMES.items()],'Different palace actors')
    check([n for n,_,_ in rows]==list(PAGES)==list(RANGES),'Missing Steam record')
    rev['一']=h('e5')
    for n,j,e in rows:
        lo,hi=RANGES[n]
        # Steam annotates an additional stop and newline in Mikhail's request.
        parts=[v for v in json.loads(j)if not v.startswith((';','*pause;','*newline;'))]
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in s.c.t.sfc.symbols(parts))
        if n==72953:
            check(raw.count(h('78e755f866'))==1,'Changed Mikhail stop')
            raw=raw.replace(h('78e755f866'),h('7855f866'))
        if n==72972:
            raw=raw[:-1]+h('242c')
        check(raw==base[0x3c0000+lo:0x3c0000+hi],'Wrong Japanese '+str(n))
        enmap={'*newline':' ','*NPCname $04':'Khalid'}
        if n in ACTORS:
            enmap[f'*NPCname ${ACTORS[n]:02x}']='@'
        words=''.join(enmap.get(x,x)for x in json.loads(e))
        check([' '.join(page.split())for page in words.split('*pause')if page.strip()]==
              [' '.join(lines)for lines in PAGES[n]],'Wrong Steam '+str(n))


def guard_storage(base,native,regions,upper,bitmap):
    stock=r.rom_bytes()
    check(base[0x67a50a:0x67a50c]==h(upper)and base[0x67a21c:0x67a220]==h('bf009869')and
          r.sha(base[s.p.BIT:s.p.BIT+0x900])==bitmap,
          'Wrong marker dispatch')
    for n,(lo,hi)in native.items():
        slot=s.c.t.c.home.slot(n)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Changed native script')
    check(set(native)==set(regions),'Missing event allocation')
    for start,stop,digest in regions.values():
        check(0x53b900<=start<stop<=0x540000 and not (start|stop)&7,'Unaligned capacity')
        check(r.sha(base[start:stop])==digest and
              base[start:stop]==base[start-0x400000:stop-0x400000]==stock[start-0x400000:stop-0x400000] and
              not any(base[s.p.BIT+(start-0x53b900)//8:s.p.BIT+(stop-0x53b900)//8]),'Occupied script storage')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        addr=int.from_bytes(m[1],'little')
        check(all(not start<=addr<stop for start,stop,_ in regions.values()),'Occupied reference')
    for n in range(3072):
        lo,bank,hi=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check(bank!=0x53 or all(hi<start%65536 or lo>=stop%65536 for start,stop,_ in regions.values()),'Event overlap')


def guard(base):
    guard_storage(base,NATIVE,REGIONS,'effa','50f3d5b57f2d28292701fd69984bd0e0a13af5c536220e41defef93ed293fef8')


def draw_name(data,line,actor,limit,draw,block,*,names=NAMES):
    check(line.count('@')==1,'Expected a single name')
    idx=len(data)
    data.extend([0x4f,0x5c,actor,0,0])
    draw(line.replace('@',names[actor]))
    data.extend(h('4e00'))
    branch=len(data)
    data[idx+3:idx+5]=bytes([branch-idx-5])*2
    template=bytes(0xfe if c=='@'else 128+s.a.batch.CODES[c]for c in line)
    wide=(s.a.batch.width(line.replace('@','WWWWWWWW'))+15)//16
    if wide>limit:
        # A final blank advance may cross a tile boundary without any ink.
        # Emitting that blank tile can also trigger an unwanted line break.
        from . import latin
        ink=latin.compose(line.replace('@','WWWWWWWW'),s.a.batch.FONT)[0]
        check(max(x for x,y in ink)<limit*16,'Edited name overflow')
        wide=limit
    for j in range(wide):
        block(bytes([0x50+j,0xff])+template)
    data[branch-1]=len(data)-branch


def event(base):
    guard(base)
    source(base)
    edits,events,marks,waits=[],{},[],{}
    def pc():
        return start+len(data)
    def block(blob):
        check(pc()+len(blob)<stop,'Block overflow '+hex(k))
        marks.append(pc())
        bits[len(data)//8]|=1<<(pc()%8)
        data.extend(blob)
    def draw(line):
        for blob in s.a.cartridge.encode_blocks(line,(s.a.batch.width(line)+15)//16,s.a.batch.FONT,limit=limit):
            block(blob)
    def emit(n):
        for i,page in enumerate(PAGES[n]):
            for j,line in enumerate(page):
                if i or j:
                    data.append(0x24)
                if n in (72542,72723):
                    # A 64-pixel reply in the original centered 144-pixel row.
                    data.extend(h('245050'))
                    line='  '+line
                if '@'in line:
                    draw_name(data,line,ACTORS[n],limit,draw,block)
                else:
                    draw(line)
            if (n==72972 and i) or n==73022:
                # Preserve the SFC trailing newline before the choice.
                data.append(0x24)
            if n in (72188,72206):
                data.append(0x24)
            elif n in (72190,72208):
                waits[k].append(pc()+1)
            else:
                waits[k].append(pc())
                data.append(0x2c)
    for k,(start,stop,_)in REGIONS.items():
        limit=14 if k in (0xb6e,0xb6f)else 8
        data,bits=bytearray(),bytearray((stop-start)//8)
        waits[k]=[]
        at,end=NATIVE[k]
        for n,(lo,hi)in RANGES.items():
            if not at<=0x3c0000+lo<end:
                continue
            data.extend(base[at:0x3c0000+lo])
            emit(n)
            at=0x3c0000+hi
        data.extend(base[at:end])
        check(pc()<stop,'Overflow '+hex(k)+' '+hex(pc()))
        events[k]=(start,pc())
        edits.extend([(s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start&65535,0x53,pc()&65535)),
                      (start,bytes(data)+b'\0'),(s.p.BIT+(start-0x53b900)//8,bytes(bits))])
    edits.append((0x67a50a,struct.pack('<H',max(end for _,end in events.values())&65535)))
    return dict(events=events,marks=marks,waits=waits,edits=edits)


def build(base):
    return yew.join(base,base,event(base)['edits'])
