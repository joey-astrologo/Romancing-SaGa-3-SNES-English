"""A companion offers to look for Gon. Keep the two native party-size tests."""
from . import foxglove as room
from .remaster import check
from contextlib import closing
import json
import sqlite3

a,f,r,h=room.a,room.f,room.r,room.h
FIRST={0x54f:0x4f9818,0x550:0x4fa5b0,0x551:0x4f8f58}
STOP={0x54f:0x4f9a38,0x550:0x4faae8,0x551:0x4f8fc0}
RANGES={0x54f:(0x7489,0x7490),0x550:(0x7494,0x74c4),0x551:(0x74d4,0x74da)}
STOPS=('instead.','instead.','boy.','this.','Gon?', "I'll go.",'stead.','instead?')


def pages(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 66505 and 66637 order by line').fetchall()
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check([n for n,j,e in rows]==[66505,66544,66637],'Unexpected voice records')
    def packed(seq):
        return b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(seq))
    ranges=list(f.sfc.event_ranges(r.rom_bytes()))
    for n,raw in ((0xb76,'33a912ef2e33a9034e024e0386ab2e33a9554e02ef2e51605c'),
                  (0xbe5,'ee33a9334e024e0358c02e33a9554e024e03587b2e576e33a9124e024e045c80532e5d33a9777b2e2e2e'),
                  (0xbe6,'33a967ed2e33a9224e024e0320ca2e5b7d'),
                  (0xbe7,'5833a933792ec25b52')):
        _,_,a0,b=ranges[n]
        check(cart[a0:b]==h(raw),'Changed shared helper '+hex(n))
    replies={}
    for event,(n,j,e)in zip(FIRST,rows):
        ja,en=json.loads(j),json.loads(e)
        lo,hi=RANGES[event]
        speech=cart[0x3b0000+lo:0x3b0000+hi]
        if event==0x551:
            check(packed(ja)==speech and en==["Let's hurry.",'*pause'],'Wrong departure')
            replies[n]=(("Let's hurry.",),)
            continue
        replies[n]={}
        for role,key in zip(f.SPEAKERS,f.HEROES):
            def part(seq):
                return seq[seq.index('*'+key)+1:seq.index('*end'+key)]
            # Expand the four original pronoun, verb and honorific calls.
            raw=speech.replace(h('0b76'),h('86ab'if role in (0,3)else'51605c'if role==5 else'ef'))
            ending=('58c0'if role==3 else'587b'if role==5 else'576e5c8053'if role in (1,2)
                    else'576e5d7b'if role==7 else'576e5d')
            raw=raw.replace(h('0be5'),h('ee'+ending))
            raw=raw.replace(h('0be6'),h('ed'if role>=6 else'20ca'if role==2 else'5b7d'))
            raw=raw.replace(h('0be7'),h('5879'if role==3 else'58c25b52'))
            check(packed(part(ja)+['*pause'])==raw,'Wrong Japanese voice '+str(n)+' '+key)
            text=''.join(part(en)).replace('*newline',' ').removesuffix('*pause')
            if event==0x550:
                first,cut,last=text.partition(STOPS[role])
                check(cut and last.startswith(' '),'Missing natural break')
                replies[n][role]=(f.wrap(first+cut,True),f.wrap(last.strip(),True))
            else:
                replies[n][role]=(f.wrap(text),)
            check(' '.join(row for page in replies[n][role]for row in page)==text,'Wrong English '+key)
    return replies


def event(base,n):
    check(r.sha(base)==a.SHA,'Expected Anemone')
    result=pages(base)
    start=FIRST[n]
    _,_,lo,hi=list(f.sfc.event_ranges(r.rom_bytes()))[n]
    left,right=RANGES[n]
    data=bytearray(base[lo:0x3b0000+left])
    marks,pauses,paths=[],[],{}
    def pc():
        return start+len(data)
    def pause():
        pauses.append(pc())
        data.append(0x2c)
    def emit(page):
        for i,row in enumerate(page):
            if i:
                data.append(0x24)
            count=(f.batch.width(row)+15)//16
            for block in a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=14 if n==0x550 else 8):
                marks.append(pc())
                data.extend(block)
    if n==0x551:
        emit(result[66637][0])
    else:
        for role,lines in result[66505 if n==0x54f else 66544].items():
            data.extend([0x33,0xa9,17*role,0x4e,2,0x4e,0])
            begin,index=len(data),len(marks)
            for i,page in enumerate(lines):
                if i:
                    pause()
                    data.extend(h('4f40'))
                emit(page)
            check(len(data)-begin<256,'Long skip '+str(role))
            data[begin-1]=len(data)-begin
            paths[role]=marks[index:]
    pause()
    data.extend(base[0x3b0000+right:hi])
    check(pc()<STOP[n],'Helper overflow '+hex(n)+' '+str(pc()-STOP[n]))
    return a.finish(base,n,start,data,marks,pauses=pauses,paths=paths)
