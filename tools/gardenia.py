"""A private translation of the government options reached through 90B."""
from contextlib import closing
import json
import re
import sqlite3

from . import azalea_run as az, batch, pidona_home as home, sfc, yew, yew_loanne as engine
from .remaster import check

r,h=az.r,bytes.fromhex
PARENT=az.SHA
ROOT=r.WORK/'gardenia'
# Separate original language records even for the repeated Help and Quit.
GROUPS={
    0x910:((53745,'Military'),(53747,'Domestic'),(53749,'Diplomacy'),(53751,'Taxes'),(53753,'Help'),(53755,'Quit')),
    0x914:((53870,'Light Tax'),(53872,'Average'),(53874,'Heavy Tax'),(53876,'Quit')),
    0x916:((53929,'Help'),(53935,'Quit')),
    0x917:((53983,'Mercenaries'),),
    0x918:((54004,'Tactics R&D'),),
    0x919:((54027,'Weapon Dev.'),),
    0x91a:((54050,'Armor Dev.'),),
    0x91b:((54072,'Castle Def.'),),
    0x937:((54756,'Social Policy'),(54758,'Industry'),(54760,'Help'),(54762,'Quit')),
    0x939:((54780,'Industry'),(54782,'Help'),(54784,'Quit')),
    0x93a:((54794,'Social Policy'),(54796,'Help'),(54798,'Quit')),
    0x943:((55012,'Low Power'),(55014,'Average'),(55016,'Full Power'),(55018,'Quit')),
}
RECORDS=sorted(n for rows in GROUPS.values()for n,_ in rows)
EXTRA={'政':'22a1','税':'22c9','説':'213d','軽':'23be','弱':'21c7','勢':'2337','研':'22eb','究':'22ec','策':'22a3'}
MARKERS=[(0x538400,0x539c00,0x5dcc30),(0x539c00,0x53b360,0x6ac000),(0x53b900,0x53fc3e,0x699800)]


def parent():
    image=(az.ROOT/'test.sfc').read_bytes()
    check(r.sha(image)==PARENT,'Wrong Azalea')
    return image


def bounds():
    p=list(sfc.pointers(r.rom_bytes()))
    return {k:(p[k-1][3],p[k][3]) for k in GROUPS}


def source(image):
    native=bounds()
    check(native==NATIVE,"Wrong source pointers")
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=sfc.reverse({h(code):glyph for code,glyph in db.execute('SELECT code,glyph FROM glyphs')})
        rev.update({x:h(value)for x,value in EXTRA.items()})
        records={}
        for k,rows in GROUPS.items():
            lo,hi=native[k]
            glyphs=[lo+u.start()+2 for u in re.finditer(h('26ec'),image[lo:hi])]
            check(len(glyphs)==len(rows),'Different menu structure')
            for (n,label),pos in zip(rows,glyphs):
                a,b=db.execute('SELECT ja_cells,en_cells FROM messages WHERE line=?',(n,)).fetchone()
                jap,eng=json.loads(a),json.loads(b)
                check(eng==['・'+label]+jap[1:]and jap[1:]in ([],['*newline'])and jap[0].startswith('・'),
                      'Changed Steam choice '+str(n))
                data=b''.join(rev[t]for t in jap[0])
                check(image[pos-1:pos-1+len(data)]==data,'Different SFC choice '+str(n))
                records[n]=(pos,pos-1+len(data),label)
    return records


def blocks(label):
    # Put x=1 of the initial bullet at the first pixel. Adjacent blocks use
    # the same overlapping glyph encoding as cartridge.encode_blocks.
    text='・ '+label
    ink,_=batch.latin.compose(text,batch.FONT)
    check(ink and min(x for x,_ in ink)==1 and max(x for x,_ in ink)<=80,'Choice bearing or width')
    total=batch.width(text)-1
    for start in range(1,total+1,16):
        x=0
        selected=[]
        for char in text:
            last=x+batch.latin.letter(char,batch.FONT)[1]
            if x<start+16 and last>=start:
                selected.append((x,0x80+tuple(batch.FONT).index(char)))
            x=last
        check(selected and 0<=start-selected[0][0]<16,'Wrong text block')
        yield bytes([0x50+start-selected[0][0],*[n for _,n in selected]])


def compile_group(image,k,records):
    low,high=NATIVE[k]
    data=bytearray()
    marks=[]
    for n,label in GROUPS[k]:
        pos,stop,_=records[n]
        data.extend(image[low:pos-1])
        for row in blocks(label):
            marks.append(len(data))
            data.extend(row)
        # Domestic uses five cells for each policy, then three for Help and
        # Quit. Keep original row time by retaining trailing blank cells.
        if k in (0x937,0x939,0x93a) and label in ('Help','Quit','Industry'):
            marks.append(len(data))
            data.extend(h('5080'))
        low=stop
    data.extend(image[low:high])
    return bytes(data),marks


AREAS={
    (0x539230,0x539358):(0x910,0x943,0x93a),
    (0x539868,0x539a30):(0x914,0x916,0x91b),
    (0x53a7b8,0x53a8e0):(0x917,0x918,0x919,0x91a),
    (0x53b030,0x53b0f8):(0x937,0x939),
}
NATIVE={
    0x910:(0x3c5932,0x3c5976),0x914:(0x3c5a5d,0x3c5af3),0x916:(0x3c5b01,0x3c5b87),
    0x917:(0x3c5b87,0x3c5bb1),0x918:(0x3c5bb1,0x3c5be3),0x919:(0x3c5be3,0x3c5c11),
    0x91a:(0x3c5c11,0x3c5c3f),0x91b:(0x3c5c3f,0x3c5c74),0x937:(0x3c6282,0x3c62e5),
    0x939:(0x3c62f2,0x3c6314),0x93a:(0x3c6314,0x3c6336),0x943:(0x3c64f4,0x3c6530),
}


def guard(image):
    check(r.sha(image)==PARENT,'Wrong government study parent')
    stock=r.rom_bytes()
    for start,stop in AREAS:
        check(image[start:stop]==image[start-0x400000:stop-0x400000]==stock[start-0x400000:stop-0x400000],'Occupied option area')
    check(image[0x5dcf30:0x5dcf32]==h('6098')and image[0x5d601c:0x5d6020]==h('bf30cc5d')and
          image[0x5d1020:0x5d1024]==h('bf00c06a'),'Different existing marker readers')
    reserved=list(AREAS)
    for start,stop in AREAS:
        origin,_,table=next(q for q in MARKERS if q[0]<=start<stop<=q[1])
        reserved.append((table+(start-origin)//8,table+(stop-origin)//8))
    check(image[0x5d6005:0x5d6009]==h('cf30cf5d'),'Different high limit reader')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d\x6a]))',image,re.S):
        address=int.from_bytes(match[1],'little')
        check(all(not lo<=address<hi for lo,hi in reserved),'Occupied government address')
    for k in range(3072):
        a,b,z=engine.event_direct.SLOT.unpack_from(image,home.slot(k))
        if k in NATIVE:
            lo,hi=NATIVE[k]
            check(a==b==z==0 and stock[lo:hi]==image[lo:hi],'Occupied government event')
        check(all((b<<16|z)<lo or (b<<16|a)>=hi for lo,hi in AREAS),'Event collision')


def event(image):
    guard(image)
    records=source(image)
    edits,marks,events=[],[],{}
    for (start,stop),keys in AREAS.items():
        origin,_,table=next(q for q in MARKERS if q[0]<=start<stop<=q[1])
        data,bits=bytearray(),bytearray((stop-start)//8)
        for k in keys:
            script,offsets=compile_group(image,k,records)
            first=start+len(data)
            data.extend(script)
            last=start+len(data)
            check(last<stop,'Government labels overflow')
            data.append(0)
            for off in offsets:
                pos=first+off
                bits[(pos-start)//8]|=1<<(pos%8)
                marks.append(pos)
            events[k]=(first,last)
            edits.append((home.slot(k),engine.event_direct.SLOT.pack(first&65535,0x53,last&65535)))
        addr=table+(start-origin)//8
        check(not any(image[addr:addr+len(bits)]),'Occupied marker')
        if start>=0x539868 and start<0x539c00:
            edits.append((0x5dcf30,(last&65535).to_bytes(2,'little')))
        edits.extend([(start,bytes(data)),(addr,bytes(bits))])
    check(set(events)==set(GROUPS),'Missing option events')
    return dict(edits=sorted(edits),events=events,marks=marks)


def build(image):
    return yew.join(image,image,event(image)['edits'])


SHA='21aa2e24135c213971b33661066d8458407b33aea765dfcdfacd52b8e610b413'
