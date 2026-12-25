"""Separate trial of Julian's shared announcement and his reply to Khalid."""
from contextlib import closing
import json
import re
import sqlite3
import struct

from . import chervil_scene as c
from .remaster import check

r,h,a=c.r,c.h,c.a
ROOT=r.WORK/'chervil-julian'
START,STOP=0x53a6c0,0x53a800
MASK,BOUND=0x5d1258,0x5d1006
CODE,END=0x6a2530,0x6a2f50
CALLERS=(0x489,0x48a,0x48c,0x48d)
TOKENS={**c.TOKENS,'Princess Guard':('4afb','2169214121a4','*NPCname $FB')}
PAGES={
    50639:(("I'm gonna join the new","Princess Guard","protecting Lady Monika."),),
    50459:(("I see. I'm headed north.",),("You keep Monika safe.",)),
    50472:(("You look after","yourself, too,","Khalid."),),
}
NATIVE={50639:(0x3b3390,0x3b33af),50459:(0x3b322b,0x3b324e),50472:(0x3b324f,0x3b325a)}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select line,label,ja_cells,en_cells from messages where line in (50639,50459,50472) order by line").fetchall()
        rev=c.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        names={i:(b,j,e)for i,b,j,e in db.execute("select slot,raw,decoded,unity_en from slots where category='characters' and slot in (4,6,251)")}
    check(r.sha(json.dumps(rows).encode())=='4cd2dffadc6c04b82a66145554262092f4e4c420cf7efd6f3e6ff9d537de6ccb',
          'Different Steam records')
    rev.update({'へ':h('9e'),'一':h('e5'),'*member $00':h('3900')})
    tokens={v[2]:k for k,v in TOKENS.items()}
    for n,label,j,e in rows:
        jp=[x for x in json.loads(j)if not x.startswith(';')]
        raw=b''.join(c.sfc.control(x)or rev[x]for x in c.sfc.symbols(jp))
        check(base[slice(*NATIVE[n])]==raw,'Different Japanese '+str(n))
        words=''.join({'*pause':'|','*newline':' ',**tokens}.get(x,x)for x in json.loads(e))
        check([' '.join(t.split())for t in words.split('|')]==[' '.join(page)for page in PAGES[n]]+[''],
              'Different English '+str(n))
    for slot,word in ((251,'Princess Guard'),(6,'Monika'),(4,'Khalid')):
        pos=0x3d1480+8*slot
        check(names[slot][0]==base[pos:pos+8]==h(TOKENS[word][1]).ljust(8,b'P')and names[slot][2]==word,
              'Different slot '+word)


def guard(base):
    stock=r.rom_bytes()
    check(r.sha(base[0x3b3113:0x3b33af])=='66d19afb37643790c11864f68ae6225001bb11c8a79581b4fdddbfcac6e65cb2'
          and all(base[c.c.show.slot(i):c.c.show.slot(i)+5]==bytes(5)for i in (*CALLERS,0x488,0x491)),
          'Changed caller or speech')
    outer=int.from_bytes(base[BOUND:BOUND+2],'little')
    check(outer in (0xa6a7,0xa6b9) and base[c.SLOT:c.SLOT+5]==a.event_direct.SLOT.pack(0xa2c8,0x53,outer)
          and base[0x6aaa30:0x6aaa32]==base[BOUND:BOUND+2] and not any(base[MASK:0x5d1280]),
          'Different previous limit or bitmap')
    for lo,hi,digest in [
            (0x67a380,0x67a42c,'497885cae7a99db78979a15aeab8804281656a5de1ef6de36ace615490e0091a'),
            (0x5d8090,0x5d80ca,'1006895b55db7bfdf8daae2ccdc0c07532c7643f17df4ea9131b6effa7b86044'),
            (0x5dc000,0x5dc0b5,'958404c6f3232d27ff88b85762c744bf06e66b549fe91d2a9c7033ff3d63e418'),
            (0x5dca40,0x5dcaf0,'6d559b090f0be23777468542e7feaa38ad2a3fc410c2eb2362c43a269ce215c9'),
            (0x67cb20,0x67cb4c,'be0772c0b1aec3aaa342eb8a12c60626c90d9b56b4cba51a55f4e00a26c71b67'),
            (0x67cba0,0x67cbad,'e91e31eb61bee36dd9d4575a7cc5f567d314ce94e81d2d169485ba11c74f468d'),
            (0x6aa930,0x6aa9c0,'f439ac248205b9f0c5497a84d3ff9241f14657bd9f668baab17f213de301293e'),
            (0x6aa9c0,0x6aa9e5,'ccd19798471257bc9d394af3edc13fc260faa4a1835230e3c23bb22ba64a0026')]:
        check(r.sha(base[lo:hi])==digest,'Changed guard '+hex(lo))
    check(base[0x5d60e5:0x5d60f2]==b'\xc9'+struct.pack('<H',outer)+h('f0045ce37a5d5cc0a96a'),
          'Different punctuation dispatch')
    for lo,hi,digest in [(START,STOP,'11fe993874348e14e08c15bc90b0c2e8e9b8ceb45c5856497404813fe3474441'),
                         (CODE,END,'e4040fdd1ed6b26921407aa20a4489dfcbd0b5cf46784c99d7f059c9b7ee84a0')]:
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000] and
              r.sha(base[lo:hi])==digest,'Changed mirrored area')
    spans=[(START,STOP),(MASK,0x5d1280),(CODE,END),(0x5dc005,0x5dc00a),(0x5dc00f,0x5dc012),(0x6aa9b1,0x6aa9c0)]
    for n in range(3072):
        l,b,u=a.event_direct.SLOT.unpack_from(base,c.c.show.slot(n))
        if b==0x53 and not n&0xfb6e:
            check(n in (0x400,0x481),'New live name caller shares the filter')
        if b==0x53 and not u&~(outer|0xa7b0):
            check(n==0x481 or (outer==0xa6a7 and n==0x4c9),'New keyboard limit shares the filter')
        check(all((b<<16|u)<lo or (b<<16|l)>=hi for lo,hi in spans),'Event collision')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d\x6a]))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi in spans),'Long reference in reclaimed space')
    return outer


def event(base):
    previous=guard(base)
    source(base)
    marks,waits,calls,actors,edits,events=[],[],{},[],[],{}
    script,table,masks=bytearray(),bytearray(),bytearray()
    def pc():
        return start+len(script)
    def block(v):
        marks.append(pc())
        script.extend(v)
    def emit(line):
        cells=(a.batch.width(line)+15)//16
        check(cells<=8,'Line too long '+line)
        blocks=list(a.cartridge.encode_blocks(line,cells,a.batch.FONT,limit=14))
        names=[k for k in TOKENS if k in line]
        if not names:
            for v in blocks:
                block(v)
            return
        word,=names
        op,raw,_=TOKENS[word]
        raw=h(raw)
        count=3 if word=='Princess Guard'else len(raw)
        first=max(0,cells-count)
        if word=='Princess Guard':
            first=0
        elif word=='Monika':
            first=(a.batch.width(line.partition(word)[0]+'W')-a.batch.width('W'))//16
        shape=a.name_window.default_masks(line,a.batch.FONT,max(cells,count))
        for v in blocks[:first]:
            block(v)
        if word=='Khalid':
            script.extend(h('4f5c040404'))
        script.extend(h(op))
        calls[pc()]=word
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0x2800+len(masks),0xd56d+len(raw),raw[:2],raw[-2:]))
        masks.extend(shape[64*first:64*(first+count)])
        if word=='Khalid':
            script.extend(h('4e023900'))
            actors.append(pc())
        for v in blocks[first+count:]:
            block(v)
    # Keep 04 91 and the original two boxes, return, flags and exit sequence.
    for index in (0x491,0x48c):
        start=START if index==0x491 else 0x53a71a
        script.clear()
        script.extend(h('4d'if index==0x491 else'049128'))
        for n in ((50639,)if index==0x491 else (50459,50472)):
            if n==50472:
                script.extend(h('294f40'))
            for i,page in enumerate(PAGES[n]):
                if i:
                    script.extend(h('4f40'))
                for j,line in enumerate(page):
                    if j:
                        script.append(0x24)
                    emit(line)
                waits.append(pc())
                script.append(0x2c)
        if index==0x48c:
            script.extend(base[NATIVE[50472][1]:0x3b326c])
        events[index]=(start,pc())
        edits.extend([(start,bytes(script)+b'\0'),(c.c.show.slot(index),a.event_direct.SLOT.pack(start&65535,0x53,pc()&65535))])
    shared,reply=(hi&65535 for _,hi in events.values())
    check(shared==0xa710 and reply==0xa7b0 and pc()<STOP and len(table)==40 and len(masks)==832 and len(actors)==1,'Storage overflow')
    bits=bytearray(40)
    for p in marks:
        bits[(p-START)//8]|=1<<(p%8)
    code=c.name_entry.assemble('chervil_julian')
    check(CODE+len(code)<=0x6a2700,'Reader overflow')
    edits.extend([(MASK,bytes(bits)),(BOUND,struct.pack('<H',reply)),(CODE,code),
                  (0x6a2700,struct.pack('<HHH',shared,reply,actors[0]&65535)),(0x6a2710,bytes(table)),(0x6a2800,bytes(masks))])
    def patch(k,old,new):
        check(base[k:k+len(old)]==old and len(new)==len(old),'Changed guard '+hex(k))
        edits.append((k,new))
    # Preserve the ferry entry time on both depths. LDA.l adds 8
    # master clocks. Initializing Y directly saves 14, offsetting the
    # six-clock cost of replacing XBA and NOP with CMP and BEQ.
    patch(0x5d80c6,h('4c12c0'),h('4c0fc0'))
    patch(0x5dc000,h('a20000 801a 0000000000 e220 4c40ca 000000 ad1bd5 c9dd04 f0f0 ebea a20500 9b'),
          h('a00000 ea 801a 5c30256a ea 5c41ca5d af1bd57e c9dd04 f0f2 c99104 f0e9 a00500'))
    # 4DD already has A16. Replace SEP / JMP / REP with two NOPs
    # around JML to save eight clocks on this path as well.
    patch(0x5dca40,h('c220'),h('eaea'))
    # Depth one. Keep D51B loaded for the more precise ID check.
    patch(0x67cba0,h('c98104'),h('896efb'))
    patch(0x6aa930,h('ad1bd5 c98104 d024'),h('c98104 d07d ad1bd5'))
    patch(0x6aa9b2,bytes(4),h('5c90256a'))
    patch(0x5d60e5,b'\xc9'+struct.pack('<H',previous),b'\x89'+struct.pack('<H',65535^(previous|reply)))
    patch(0x6aa9c6,h('d019'),h('d0f0'))
    patch(0x6aa9b8,bytes(4),h('5cf0256a'))
    return dict(edits=edits,events=events,marks=marks,waits=waits,calls=calls,actors=actors)


def build(base):
    return c.yew.join(base,base,event(base)['edits'])
