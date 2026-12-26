"""Monika's attendant and the four conversations reached through her door."""
from contextlib import closing
import json
import sqlite3
from . import delphinium as b,cartridge
from .remaster import check

r,f,p,h=b.r,b.f.a.f,b.f.c,b.f.a.h
ROOT=r.WORK/'larkspur-quarters'
REGIONS=((0x756a88,0x756f58,(0x439,0x43a,0x43b,0x44f)),(0x756f70,0x757410,(0x43c,)))
JOBS={0x439:(52087,),0x43a:(52105,),0x43b:(52111,),0x43c:(52126,52138,52148,52158),0x44f:(52444,)}
MONIKA='3335ac04503336ac04503337ac04503330cc4e020450'
INTRO='338077043b338089043c4d'
NEXT='049f3204a1'
END='37be37be043136bd083681004000060b393516821196'
PAGES={
 52087:(('You need to let yourself rest now','and then. The world can turn','without you for a few hours.'),
        ("Why don't you relax in your room?",)),
 52105:(('@...',),),
 52111:(('Excellent timing! My brother says','it would be all right for me to leave',
         'the castle for a short while. Would','you be so kind as to escort me?'),),
 52126:(('@, what choice','have I but to wed? My brother','has already made up his mind.'),),
 52138:(('Lady Monika...',),('...is that truly what','your heart desires?')),
 52148:(('@,',"I can't stay here...",'Please, help me escape.'),),
 52158:(('Okay... But on one condition.',),('I will go with you. If Lord Mikhail','found out I helped you run away,',
         "he'd roast me over an open fire.")),
 52444:(("These are Lady Monika's quarters.",),('Please refrain from entering.',))}
NATIVE={0x439:(0x1afb,0x1b35),0x43a:(0x1b35,0x1b44),0x43b:(0x1b44,0x1b7d),0x43c:(0x1b7d,0x1c3b),0x44f:(0x1e84,0x1eb9)}
PRE={52105:INTRO,52126:'29',52138:'4d28',52148:'2a2a29',52158:'2b404f1d28',52444:MONIKA}
POST={52111:NEXT,52158:END}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'慮':h('23e5'),'望':h('2269'),'*member $00':h('3900')})
        names={'*member $00':'@','*NPCname $00':'@'}
        for i,label in ((0,'Julian'),(5,'Mikhail'),(6,'Monika')):
            at,raw,en=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=?",(i,)).fetchone()
            check(en==label and base[at:at+8]==raw,'Wrong royal name')
            if i:
                names[f'*NPCname ${i:02X}']=label
        native={}
        for n,pages in PAGES.items():
            jp,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            native[n]=b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([v for v in jp if not v.startswith(';')]))
            text=''.join(names.get(w,w)for w in en).replace('*newline',' ')
            check([' '.join(page.split())for page in text.split('*pause')if page.strip()]==[' '.join(rows)for rows in pages],
                  'Wrong Steam English '+str(n))
            check(text.count('*pause')=={52105:0,52444:1}.get(n,len(pages)),'Wrong Steam pause')
    # SFC has fewer manual waits and one optional break. Its 43C ellipses are a separate page.
    native[52087]=native[52087].replace(h('2c24'),h('24')).replace(h('642475'),h('6475')).removesuffix(h('2c'))
    for n,(lo,end)in NATIVE.items():
        raw=b''.join(h(PRE.get(line,''))+native[line]+h(POST.get(line,''))for line in JOBS[n])
        check(base[0x3b0000+lo:0x3b0000+end]==raw,f'Wrong original {n:X} '+raw.hex())


def edits_for(base,first,stop,group,draw_pages=PAGES):
    data=bytearray()
    edits,events,marks,waits,paths=[],{},[],{},{}
    def pc():
        return first+len(data)
    for n in group:
        slot=f.slot(n)
        check(base[slot:slot+5]==bytes(5),'Used selector')
        start=pc()
        for line in JOBS[n]:
            data.extend(h(PRE.get(line,'')))
            paths[line]=[]
            for i,rows in enumerate(draw_pages[line]):
                if i:
                    data.extend(h('2c4f40'))
                limit=8 if line in (52138,52148)else 13
                check(len(rows)<=(3 if limit==8 else 4),'Panel height')
                for j,text in enumerate(rows):
                    if j:
                        data.append(0x24)
                    count=(f.batch.width(text.replace('@','WWWWWWWW'))+15)//16
                    check(1<=count<=limit,'Panel width '+text)
                    if '@'in text:
                        template=bytes(255 if c=='@'else 128+f.batch.CODES[c]for c in text)
                        blocks=[bytes([0x50+k,255])+template for k in range(count)]
                    else:
                        blocks=cartridge.encode_blocks(text,count,f.batch.FONT,limit=limit)
                    for block in blocks:
                        paths[line].append(pc())
                        marks.append(pc())
                        data.extend(block)
                waits[line,i]=pc()
            if line in (52111,52126,52138,52148,52158):
                data.append(0x2c)
            data.extend(h(POST.get(line,'')))
        events[n]=start,pc()
        edits.append((slot,f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=stop,'Panel script overflow '+hex(pc()))
    offset=p.LOW+(first-0x750000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-first)//8]|=1<<(m%8)
    check(base[offset:offset+len(bits)]==bytes(len(bits)),'Occupied bitmap')
    edits.extend([(first,bytes(data)),(offset,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths)


def event(base):
    check(r.sha(base)==b.SHA,'Wrong Delphinium')
    source(base)
    info=dict(edits=[],events={},marks=[],waits={},paths={},lines=tuple(PAGES))
    for first,stop,group in REGIONS:
        check((first,stop)in p.free(b.f.n.read()) and
              base[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],'Not mirrored')
        for tag,part in edits_for(base,first,stop,group).items():
            if isinstance(part,dict):
                info[tag].update(part)
            else:
                info[tag].extend(part)
    return info


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='07f8d7944ff2c406b373e75010179621d9fb275ae611aa13198912a8f89a9af8'
FINAL=ROOT/SHA[:8]
