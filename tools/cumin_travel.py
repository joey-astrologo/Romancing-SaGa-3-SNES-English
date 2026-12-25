"""Loanne travel plans. Both shared replies have four Steam voices."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import cumin_sisters_check as previous,tarragon_show as show,name_entry
from .remaster import check

s,r=previous.s,previous.r
a,c,h,sfc=s.a,s.c,s.h,s.t.q.c.sfc
ROOT=r.WORK/'cumin-travel'
START,STOP=0x53dff0,0x53e218
BIT=0x67aaa0
NATIVE={0x490:(0x3b3381,0x3b338f),0x492:(0x3b33af,0x3b33bd)}
LINES={
    0x490:{0:("I'll go to Pidona","with Tom."),3:("I'll follow Tom","to Pidona."),
           4:("I hope to join Tom","on his way to Pidona."),5:("I'm gonna head to","Pidona with Tom.")},
    0x492:{0:("Thought I'd head","north with Khalid."),1:("I believe I'll make","my way north","alongside Khalid."),
           4:("If Khalid is okay","with it, I'll go","north with him."),5:("Khalid's goin' north,","and I am, too.")}}
REGIONS=((START,STOP,'51b043ab75102eb786ac5705002f2a818c22dd8c2006abaaa60208c73620990b'),
         (BIT,0x67ab60,'4701871ab1207bb6ba8edfef8d9eee96dcfb8e49eda4ab4cf9c5245da8b5b133'),
         (0x6a3900,0x6a3b00,'f40c622f6c803e4a97f3aeb52ce95cd202677c2e8495b387207806f8c862319b'),
         (0x6a8700,0x6a8e00,'33ea38c22a7d1ff8b574ab151e8966ba0a83fb2da3e10d4eb086c3324f20b476'))


def parent():
    base=s.build(s.parent())
    check(r.sha(base)==previous.SHA,'Unexpected parent')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,label,ja_cells,en_cells from messages where line in (50600,50658) order by line').fetchall()
        rev=sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        slots=db.execute("select raw,unity_en from slots where (category='characters'and slot=4)or(category='places'and slot=0) order by slot").fetchall()
    check(r.sha(json.dumps(rows).encode())=='ce561c638e8aca7a587b2e065628c7c05a8b85d0277777b72ac474bed31764bf'
          and slots==[(base[0x3d1dc0:0x3d1dca],'Pidona'),(base[0x3d14a0:0x3d14a8],'Khalid')],'Changed travel records')
    rev.update({'*place $00':h('3b00'),'*NPCname $04':h('4a04'),'へ':h('9e')})
    tail=base[0x3cd9cd:0x3cd9eb]
    check(tail==h('33a9470b8c33a9224e024e0369c22e7dc26933a956752e33a9442e2ec55d'),'Different grammar')
    for k,(_,_,ja,en)in zip(NATIVE,rows):
        raw=base[slice(*NATIVE[k])]
        check(raw[9:]==h('0b8be72c24'),'Different wait or suffix')
        for role,lines in LINES[k].items():
            actor=show.ROLES[role]
            def part(data):
                seq=json.loads(data)
                return [x for x in seq[seq.index('*'+actor)+1:seq.index('*end'+actor)]if not x.startswith(';')]
            jp=b''.join(sfc.control(x)or rev[x]for x in sfc.symbols(part(ja)))
            end={4:tail[17:18],5:tail[17:18]+tail[21:22]}.get(role,tail[15:17])
            check(jp==raw[:9]+end+raw[11:12],'SFC voice mismatch '+actor)
            text=''.join({'*place $00':'Pidona','*NPCname $04':'Khalid','*pause':''}.get(x,x)for x in part(en))
            check(text==' '.join(lines),'Changed wording '+actor)


def guard(base):
    stock=r.rom_bytes()
    check(base[0x67a50a:0x67a50c]==h('93dd')and
          r.sha(base[0x5dc000:0x5dc022])=='1abcc06e1ac4a9a69c184fe4abf0a476791458845bf15688b925e28d23b90752'and
          r.sha(base[0x6a2530:0x6a2590])=='e6429a68a5031941f088af9bd7b2bac5eef70160810850b2fd4dc1c49cda108b'and
          base[0x6a2700:0x6a2702]==h('10a7')and
          r.sha(base[0x6a2612:0x6a2670])=='69ce3cd0e6f2b27d04dec9ef87beaa41c06e386a87b76ddd05b42578fd744f0f','Different dispatch')
    for k,(lo,hi)in NATIVE.items():
        slot=c.home.slot(k)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Different script or slot')
    for lo,hi,pin in REGIONS:
        check(r.sha(base[lo:hi])==pin and base[lo:hi]==stock[lo-0x400000:hi-0x400000]==base[lo-0x400000:hi-0x400000],
              'Occupied space '+hex(lo))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67\x6a]))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi,_ in REGIONS),'Occupied reference')
    for n in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,c.home.slot(n))
        check(bank!=0x53 or hi<START%65536 or lo>=STOP%65536,'Event overlap')


def event(base):
    guard(base)
    source(base)
    data,table,masks=bytearray(),bytearray(),bytearray()
    events,marks,calls,pauses,paths,edits={},[],{},{},{},[]
    def pc():
        return START+len(data)
    def block(blob):
        marks.append(pc())
        data.extend(blob)
    def emit(text):
        count=(a.batch.width(text)+15)//16
        check(count<=8,'Long line '+text)
        blocks=list(a.cartridge.encode_blocks(text,count,a.batch.FONT,limit=14))
        if word in text:
            first=min(max(0,count-len(raw)),a.batch.width(text.partition(word)[0]+'W')//16)
            for blob in blocks[:first]:
                block(blob)
            data.extend(op)
            calls[pc()]=(k,role,raw)
            table.extend(struct.pack('<HHH2s2s',pc()&65535,0x8700+len(masks),0xd56d+len(raw),raw[:2],raw[-2:]))
            shape=a.name_window.default_masks(text,a.batch.FONT,max(count,first+len(raw)))
            masks.extend(shape[64*first:64*(first+len(raw))])
            blocks=blocks[first+len(raw):]
        for blob in blocks:
            block(blob)
    for k,(lo,hi)in NATIVE.items():
        start=pc()
        word,op,raw=('Pidona',h('3b00'),h('e0d996'))if k==0x490 else('Khalid',h('4a04'),h('9ba9e5d9'))
        jumps={}
        for role in LINES[k]:
            data.extend([0x33,0xa9,role*17,0x4e,0])
            jumps[role]=len(data)
        # Keep unlisted roles on the original grammar path.
        data.extend(base[lo:hi-2]+h('4e00'))
        exits=[len(data)]
        for role,lines in LINES[k].items():
            jump=len(data)-jumps[role]
            check(0<jump<256,'Travel branch too long')
            data[jumps[role]-1]=jump
            begin=len(marks)
            for i,line in enumerate(lines):
                if i:
                    data.append(0x24)
                emit(line)
            paths[k,role]=marks[begin:]
            if role!=next(reversed(LINES[k])):
                data.extend(h('4e00'))
                exits.append(len(data))
        # A shared 2C 24 at the event limit avoids a separate return frame
        # between the button press and the next menu's selection highlight.
        for end in exits:
            check(len(data)-end<256,'Travel return too far')
            data[end-1]=len(data)-end
        for role in range(8):
            pauses[k,role]=pc()
        data.extend(base[hi-2:hi])
        events[k]=(start,pc())
        edits.append((c.home.slot(k),a.event_direct.SLOT.pack(start&65535,0x53,pc()&65535)))
        data.append(0)
    code=name_entry.assemble('cumin_travel')
    intro=name_entry.assemble('cumin_announcement')
    check(len(intro)<=96 and pc()<=STOP and len(table)==80 and len(masks)==1792 and len(code)<=128,'Travel allocation '+hex(pc()))
    bits=bytearray((STOP-0x53de00)//8)
    for p in marks:
        bits[(p-0x53de00)//8]|=1<<(p%8)
    edits.extend([(START,bytes(data)),(BIT,bytes(bits)),(0x67a50a,struct.pack('<H',pc()-1&65535)),
                  (0x5dc018,h('896cfb')),(0x6a2530,intro),(0x6a3900,code),
                  (0x6a3980,struct.pack('<HH',*(i&65535 for _,i in events.values()))),
                  (0x6a3a00,bytes(table)),(0x6a8700,bytes(masks))])
    return dict(events=events,edits=edits,marks=marks,calls=calls,pauses=pauses,paths=paths)


def build(base):
    return s.t.q.c.yew.join(base,base,event(base)['edits'])
