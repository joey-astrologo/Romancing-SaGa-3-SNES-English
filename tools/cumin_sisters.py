"""Sarah and Ellen's conversations with Julian in the Loanne pub."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import cumin_thomas_check as previous,name_entry
from .remaster import check

t=previous.t
c,r,h,a=t.c,t.r,t.h,t.a
ROOT=r.WORK/'cumin-sisters'
START,STOP=0x53d890,0x53de00
BIT=0x67a9f2
RANGES={50398:(0x3b3198,0x3b31a7),50412:(0x3b31ae,0x3b31fc),50452:(0x3b3225,0x3b3228),
        50489:(0x3b326e,0x3b327b),50498:(0x3b327e,0x3b328b),50510:(0x3b32a0,0x3b32d2),50528:(0x3b32dd,0x3b32ee)}
PAGES={
    50398:(('Sarah,',"do you think you'll",'go back to Sinon?'),),
    50412:(('I get it.',),("After all we've been through,",'who could go back to the simple','lives we once led?'),
           ("May be a while 'til we see each",'other again, Sarah.','Take care of yourself.')),
    50452:(('...',),),
    50489:(('Ellen,',"what're your plans",'from here on out?'),),
    50498:(('I understand.','All the best!'),),
    50510:(('"All the best"!?',),('What kind of canned','response is that?'),
           ('He was practically','groveling over me','just a few days ago!')),
    50528:(("Plans? You know I've",'never been one to','think that far ahead.'),)
}
NATIVE={0x48a:(0x3b3196,0x3b320e),0x48b:(0x3b320e,0x3b3228),
        0x48d:(0x3b326c,0x3b32d2),0x48e:(0x3b32d2,0x3b3346)}
SPEECH={0x48a:(50398,50412),0x48b:(50452,),0x48d:(50489,50498,50510),0x48e:(50528,)}
REGIONS=((0x53dc30,STOP,'47b799ca1a2908e4d15365e3d8b4caa6cda9e8cc1ef3a04d0b1953318344f355'),
         (0x67aa64,0x67aaa0,'c7b3e17815e415ab1c7a4d6dd92eb686d3bf3153f3a35aa9d48b8e4ba6ab6cd3'),
         (START,0x53dc20,'01de5445dd8bbfb84d9d70886e7fe3b00dd4d8d630abf3098e8c87178aa1e179'),
         (0x6a3640,0x6a3b00,'ec9f97aabe4c53475657de9475b0805f6633c60480ab582e6b0c1ea718f0552c'))


def parent():
    base=t.build(c.read())
    check(r.sha(base)==previous.SHA,'Different Thomas parent')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select line,label,ja_cells,en_cells from messages where line in (50398,50412,50452,50489,50498,50510,50528) order by line").fetchall()
        rev=t.q.c.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        slots=db.execute("select raw,unity_en from slots where (category='characters'and slot in(1,2))or (category='places'and slot=10) order by slot").fetchall()
    check(r.sha(json.dumps(rows).encode())=='59481a35185ebc59e685ee923067ac50858df78e7af3b694e23e9771711c7b17'
          and slots==[(base[0x3d1488:0x3d1490],'Ellen'),(base[0x3d1490:0x3d1498],'Sarah'),(base[0x3d1e24:0x3d1e2e],'Sinon')],
          'Different Steam records or names')
    rev.update({'*place $0a':h('3b0a'),'*member $00':h('3900'),'験':h('23a4'),'態':h('2265')})
    for n,label,j,e in rows:
        jp=[x for x in json.loads(j)if not x.startswith(';')]
        raw=b''.join(t.q.c.sfc.control(x)or rev[x]for x in t.q.c.sfc.symbols(jp))
        if n==50412:
            # One extra line break before いかないよな in the remaster.
            check(raw[38:41]==h('245256'),'Moved Japanese break')
            raw=raw[:38]+raw[39:]
        check(raw==base[slice(*RANGES[n])],'Different Japanese '+str(n))
        actor='Ellen'if n==50489 else 'Sarah'
        words=''.join({'*member $00':actor,'*pause':'|','*newline':' '}.get(x,x)for x in json.loads(e))
        # Steam repeats the preceding pause at the start of both questions.
        check([' '.join(x.split())for x in words.strip('|').split('|')]==[' '.join(p)for p in PAGES[n]],'Different words '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(base[0x67a50a:0x67a50c]==h('82d8')and not any(base[BIT:0x67aa64])and
          base[0x6a33a9:0x6a33ad]==h('5c80e067')and base[0x6a2612:0x6a2616]==h('a57bdf14'),
          'Changed Thomas reader')
    for k,(lo,hi)in NATIVE.items():
        slot=c.home.slot(k)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Different caller or flags')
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
    edits,marks,calls,events,pauses=[],[],{},{},{}
    def pc():
        return START+len(data)
    def block(blob):
        marks.append(pc())
        data.extend(blob)
    def emit(text,limit):
        count=(a.batch.width(text)+15)//16
        check(count<=limit,'Long line '+text)
        blocks=list(a.cartridge.encode_blocks(text,count,a.batch.FONT,limit=14))
        actor=1 if 'Ellen' in text else 2 if 'Sarah' in text else None
        if actor:
            index=len(data)
            data.extend([0x4f,0x5c,actor,0,0])
        token={'Sarah,':('3900','8ca8',0),'Ellen,':('3900','85abae',0),
               'go back to Sinon?':('3b0a','8d9aae',3)}.get(text)
        if token:
            op,raw,first=token
            for blob in blocks[:first]:
                block(blob)
            data.extend(h(op))
            name=h(raw)
            calls[pc()]=name
            table.extend(struct.pack('<HHH2s2s',pc()&65535,0x3700+len(masks),0xd56d+len(name),name[:2],name[-2:]))
            shape=a.name_window.default_masks(text,a.batch.FONT,max(count,first+len(name)))
            masks.extend(shape[64*first:64*(first+len(name))])
            blocks=blocks[first+len(name):]
        for blob in blocks:
            block(blob)
        if actor:
            data.extend(h('4e00'))
            branch=len(data)
            data[index+3:index+5]=bytes([branch-index-5])*2
            line=text.replace('Sarah'if actor==2 else'Ellen','@')
            template=bytes(0xfe if ch=='@'else 128+a.batch.CODES[ch]for ch in line)
            wide=(a.batch.width(line.replace('@','WWWWWWWW'))+15)//16
            check(wide<=limit,'Edited name too wide')
            for i in range(wide):
                block(bytes([0x50+i,0xff])+template)
            data[branch-1]=len(data)-branch
    for k in (0x48a,0x48b,0x48e,0x48d):
        begin,end=NATIVE[k]
        if k==0x48d:
            check(pc()<=0x53dc20,'Overlap at DC25')
            data.extend(base[pc():0x53dc30])
        start=pc()
        for n in SPEECH[k]:
            lo,hi=RANGES[n]
            data.extend(base[begin:lo])
            begin=hi
            pauses[n]=[]
            for i,lines in enumerate(PAGES[n]):
                if i or n in (50398,50489,50498):
                    data.extend(h('4f40'))
                for j,line in enumerate(lines):
                    if j:
                        data.append(0x24)
                    emit(line,13 if n==50412 else 8)
                if n!=50510 or i!=2:
                    pauses[n].append(pc())
                    data.append(0x2c)
        data.extend(base[begin:end])
        events[k]=(start,pc())
        edits.append((c.home.slot(k),a.event_direct.SLOT.pack(start&65535,0x53,pc()&65535)))
        data.append(0)
    bits=bytearray((STOP-START)//8)
    check(pc()<=STOP,'Script end '+hex(pc()))
    for p in marks:
        bits[(p-START)//8]|=1<<(p%8)
    code=name_entry.assemble('cumin_sisters')
    check(len(code)<=128 and len(table)==30 and len(masks)==512,'Font reader overflow')
    edits.extend([(START,bytes(data)),(BIT,bytes(bits)),(0x67a50a,struct.pack('<H',pc()-1&65535)),
                  (0x6a33a9,h('5c40366a')),(0x6a3640,code),(0x6a36c0,struct.pack('<HH',*(events[k][1]&65535 for k in (0x48a,0x48d)))),
                  (0x6a36d0,bytes(table)),(0x6a3700,bytes(masks))])
    return dict(edits=edits,marks=marks,calls=calls,events=events,pauses=pauses)


def build(base):
    return t.q.c.yew.join(base,base,event(base)['edits'])
