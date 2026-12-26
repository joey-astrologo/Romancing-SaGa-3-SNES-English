"""Zweig townsfolk, their two map discoveries and the Zestful Zweig."""
from contextlib import closing
import json
import sqlite3
from . import dianthus as parent
from .remaster import check

r,h,f,p=parent.r,parent.parent.ports.h,parent.parent.ports.f,parent.parent.ports.p
ROOT=r.WORK/'zweig-streets'
GROUPS=((0x7516c0,0x751a10,(0x5a1,0x5a2,0x5a3,0x5a4)),(0x752050,0x7521f8,(0x5c8,0x5c9)))
LINES={0x5a1:(81074,),0x5a2:(81087,),0x5a3:(81099,),0x5a4:(81113,),0x5c8:(82362,82365,82367,82369),0x5c9:(82384,)}
ACTORS={0x5a1:0x384439,0x5a2:0x384442,0x5a3:0x384450,0x5a4:0x384449,0x5c8:0x3844df}
HEAD={81074:'4d',81113:'4d',82362:'4b034d',82365:'282526',82367:'26',82369:'26'}
TAIL={0x5a1:'351582',0x5a2:'351582',0x5a3:'351484',0x5c8:'272a2a2f05c905ca4f4f0b33290b34'}
PAGES={
 81074:(('Peculiar animals have','been sighted scurrying','around Westos Forest.'),),
 81087:(('Everyone talks about the eccentric','inventor living in a mansion in','Westos Forest.'),),
 81099:(('Northwest of here,',),('beyond the mountains,',),('lies a small village called Kyrdlund.',)),
 81113:(('Nowhere in the world','can compare to Zweig!'),),
 82362:(('Welcome to the','Zestful Zweig.'),),82365:(('Got any information?',),),
 82367:(('Part with ally.',),),82369:(('Banter.',),),
 82384:(("Can't say I've heard",'much of anything.'),)}
PADDING={81074:0,81087:2,81099:24,82369:1,82384:3}


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 81074 and 81113 or line between 82362 and 82384')}
        places={k:(a,b,s)for k,a,b,s in db.execute(
            "select slot,offset,raw,unity_en from slots where category='places' and slot in (19,20,74)")}
    check(set(msgs)==set(PAGES),'Changed town lines')
    rev['派']=h('22b0')
    rev['一']=h('e5')
    subs={}
    for k,name in [(19,'Kyrdlund'),(20,'Zweig'),(74,'Westos Forest')]:
        a,b,s=places[k]
        check(s==name and cart[a:a+10]==b,'Changed town name')
        tag=f'*place ${k:02x}'
        rev[tag]=bytes([0x3b,k])
        subs[tag]=name
    for k,addr in ACTORS.items():
        check(cart[addr:addr+2]==k.to_bytes(2,'little'),'Wrong speaker')
    for n,_,lo,hi in f.sfc.event_ranges(r.rom_bytes()):
        if n not in LINES:
            continue
        stream=bytearray()
        for k in LINES[n]:
            jp,en=msgs[k]
            cells=[x for x in jp if x and not x.startswith(';')]
            if k in (81074,81087,81099):
                check(cells.pop()=='*pause','Wrong end wait')
            if k==81099:
                # The native town name supplies the final ト sound.
                check(cells[3]=='という','Changed Kyrdlund particle')
                cells[3]='いう'
            stream.extend(h(HEAD.get(k,'')))
            stream.extend(b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols(cells)))
            words=''.join(subs.get(x,x)for x in en).replace('*newline',' ')
            check([s.strip()for s in words.split('*pause')if s.strip()]==[' '.join(rows)for rows in PAGES[k]],
                  'Changed English '+str(k))
        stream.extend(h(TAIL.get(n,'')))
        check(cart[lo:hi]==stream,'Changed Japanese '+hex(n))


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Dianthus')
    source(cart)
    edits,events,marks,waits,paths=[],{},[],{},{}
    free=p.free(parent.f.n.read())
    for first,stop,scripts in GROUPS:
        check((first,stop)in free and cart[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],'Used gap')
        data=bytearray()
        def pc():
            return first+len(data)
        for n in scripts:
            check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Used selector')
            start=pc()
            paths[n]=[]
            for k in LINES[n]:
                waits[k]=[]
                data.extend(h(HEAD.get(k,'')))
                limit=13 if n in (0x5a2,0x5a3)else 8
                for i,rows in enumerate(PAGES[k]):
                    if i:
                        data.extend(h('2c4f40'))
                    for j,row in enumerate(rows):
                        if j:
                            data.append(0x24)
                        length=(f.batch.width(row)+15)//16
                        for block in parent.f.a.cartridge.encode_blocks(row,length,f.batch.FONT,limit=limit):
                            if k==81074 and len(paths[n])==20:
                                data.extend(h(TAIL[n]))
                            marks.append(pc())
                            paths[n].append(pc())
                            data.extend(block)
                    if k in (82365,82367):
                        data.append(0x24)
                    if not i:
                        data.extend(h('4e0150')*PADDING.get(k,0))
                        if n in (0x5a2,0x5a3):
                            data.extend(h(TAIL[n]))
                    waits[k].append(pc())
            if n==0x5c8:
                data.extend(h(TAIL[n]))
            events[n]=start,pc()
            edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Zweig overflow')
        bits=bytearray((len(data)+7)//8)
        at=p.LOW+(first-0x750000)//8
        for m in marks:
            if first<=m<pc():
                bits[(m-first)//8]|=1<<(m%8)
        check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied bitmap')
        edits.extend([(at,bytes(bits)),(first,bytes(data))])
    return dict(events=events,marks=marks,edits=edits,waits=waits,paths=paths)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])
