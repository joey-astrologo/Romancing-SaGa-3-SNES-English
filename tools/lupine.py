"""Yarmouth's residents and the Seahawk in the lower half of bank 75."""
from contextlib import closing
import json
import sqlite3
from . import calendula as parent
from .remaster import check

b=parent.f
f,r,h,p=b.a.f,b.r,b.a.h,b.c
ROOT=r.WORK/'lupine'
GROUPS=((0x750a18,0x751210,(0x61f,0x620,0x621,0x622,0x623)),
        (0x751a28,0x752038,(0x628,0x62a,0x62c,0x62d)))
PEOPLE={0x61f:0x384e22,0x620:0x384e14,0x621:0x384e1b,0x622:0x384e29,
        0x623:0x384eb7,0x62a:0x384ec0,0x62c:0x384ea0}
LINES={0x61f:(78930,),0x620:(78939,),0x621:(78955,),0x622:(78964,),0x623:(78977,),
       0x628:(79019,),0x62a:(79043,),0x62c:(79070,79075,79077,79079,79088),0x62d:(79100,)}
PRE={78930:'4d',78955:'4d',78964:'34d9040621',78977:'34d9040628',79019:'4d',
     79043:'4d',79070:'4b014d29',79075:'282526',79077:'26',79079:'26',79088:'272a2a2f062d062e4f1d',79100:'08b7'}
PAGES={
 78930:(('Robin is the talk of the','town here in Yarmouth!'),),
 78939:(('The Dophore Group serves as the',"backbone of Yarmouth's economy."),
        ('Fullbright and Rzhyev have nothing','on its vast network of contacts,','and in fact it serves as the face','of our great land.')),
 78955:(('I wish I were as','strong as Robin!'),),
 78964:(('That Robin character is always','trying to sabotage the Dophore Group.','You hafta wonder if a rival group','is paying him to do it.'),),
 78977:(('The Dophore Group will do anything','in its quest for coin...even engaging','in illicit and immoral activities.'),),
 79019:(("We'd be in real trouble",'if the Dophore Group','were to go bankrupt.'),),
 79043:(('Welcome...',),),
 79070:(('Welcome to the','Seahawk!'),),
 79075:(('Heard anything lately?',),),
 79077:(('Part with ally.',),),
 79079:(('Banter.',),),
 79088:(('Have you heard of Ravishing Robin?',),("He's been protectin' us from the",'tyrannical practices of the','Dophore Group.'),('He keeps the city safe and is','quite the looker, to boot!')),
 79100:(("There's nothin'",'much out of the','ordinary here.'),)}
WIDE=(78939,78964,78977,79088)


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev['へ']=h('9e')
        table={k:(json.loads(j),json.loads(e))for k,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 78930 and 79100')}
    for n,addr in PEOPLE.items():
        check(cart[addr:addr+2]==n.to_bytes(2,'little'),'Wrong Yarmouth resident')
    for n,_,lo,end in f.sfc.event_ranges(r.rom_bytes()):
        if n not in LINES:
            continue
        expected=bytearray()
        for line in LINES[n]:
            jp,en=table[line]
            if line==79088:
                check(jp[-2]=='*newline','Wrong native automatic wrap')
                del jp[-2]
            expected.extend(h(PRE.get(line,'')))
            expected.extend(b''.join(f.sfc.control(v)or rev[v]for v in f.sfc.symbols(jp)))
            text=[' '.join(s.split())for s in ''.join(en).replace('*newline',' ').split('*pause')if s.strip()]
            check(text==[' '.join(page)for page in PAGES[line]],'Wrong Steam text '+str(line))
        check(expected==cart[lo:end],f'Wrong Yarmouth source {n:03X}')


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Calendula')
    source(cart)
    spans=p.free(b.n.read())
    edits,events,marks,paths,waits=[],{},{},{},{}
    for first,stop,group in GROUPS:
        check((first,stop)in spans and cart[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],'Occupied storage')
        data=bytearray()
        def pc():
            return first+len(data)
        for n in group:
            check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Existing selector')
            start=pc()
            for k in LINES[n]:
                paths[k]=[]
                waits[k]=[]
                if k in (79077,79079):
                    data.append(0x24)
                if k==79088:
                    data.extend(h('4e0150')*4)
                    waits[79079].append(pc())
                data.extend(h(PRE.get(k,'')))
                limit=13 if k in WIDE else 8
                for i,page in enumerate(PAGES[k]):
                    if i:
                        data.extend(h('2c4f40'))
                    for j,row in enumerate(page):
                        if j:
                            data.append(0x24)
                        count=(f.batch.width(row)+15)//16
                        check(0<count<=limit,'Line overflow '+row)
                        for block in b.n.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit):
                            paths[k].append(pc())
                            marks[pc()]=n
                            data.extend(block)
                    if k not in (79070,79075,79077,79079):
                        waits[k].append(pc())
            events[n]=(start,pc())
            edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Field overflow')
        offset=p.LOW+(first-0x750000)//8
        bits=bytearray((len(data)+7)//8)
        for addr in marks:
            if first<=addr<stop:
                bits[(addr-first)//8]|=1<<(addr%8)
        check(cart[offset:offset+len(bits)]==bytes(len(bits)),'Occupied positions')
        edits.extend([(first,bytes(data)),(offset,bytes(bits))])
    return dict(events=events,edits=edits,marks=list(marks),paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
