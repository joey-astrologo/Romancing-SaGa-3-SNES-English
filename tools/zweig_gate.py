"""Zweig Castle, tournament eligibility, registration and the guard's explanation."""
from contextlib import closing
import json
import sqlite3
from . import fuchsia as parent
from .remaster import check

b=parent.town
r,h,p,f=b.r,b.h,b.p,b.f
ROOT=r.WORK/'zweig-gate'
SPACE={0x5cc:(0x752a48,0x752d20),0x5d2:(0x752d20,0x752e20),0x5cf:(0x7504e0,0x750718)}
LINES={0x5cc:(82439,82450,82460,82471,82473,82475),0x5cf:(82703,),0x5d2:(82770,82774,82780)}
PAGES={
 82439:(('This splendorous castle','belongs to the duke','of Zweig.'),),
 82450:(('You here to be in','the tournament?'),),
 82460:(('You folks here to','participate in the','tournament?'),),
 82471:(('Sign me up!',),),82473:(('Tournament?',),),82475:(('No.',),),
 82770:(('Hey! Lemme see','your face!'),('...',)),
 82774:(("Ain't you the marquis","of Loanne's sister!?"),),
 82780:(("N-no! I'm afraid","you're mistaken!"),),
 82703:(('How can you not know about the',"tournament!? I'll bring you up to",'speed.'),
        ("The Duke is hostin' a tourney","welcomin' brave warriors from",'all over to compete in teams.'),
        ("There're no rules 'bout the size of",'teams or way ya fight.'),
        ('If your team wins, the Duke hisself','will honor and reward ya.'))}
GATE=h('338dff2e2e')
COUNT=h('41f019f3450001')
MENU=h('2a282526')
START,TAIL,END=0x3b9756,0x3b9799,0x3b993b


def source(cart):
    native=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rows={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 82439 and 82475 or line=82703 or line between 82770 and 82780')}
    check(set(rows)==set(PAGES),'Different guards')
    check(cart[START:END]==native[START:END]and cart[0x384462:0x384464]==h('cc05')
          and cart[0x3cd866:0x3cd871]==COUNT+h('2e2e20b7'),'Changed guards')
    rev.update({k:h(code)for k,code in zip('説式制限優','213d 23a9 22c2 232a 22e6'.split())})
    jp={}
    for n,(j,e)in rows.items():
        words=''.join(e).replace('*newline',' ')
        en=[' '.join(x.split())for x in words.split('*pause')if x.strip()]
        pages=[' '.join(x)for x in PAGES[n]]
        if n==82703:
            pages[2:]=[' '.join(pages[2:])]
        check(en==pages,'Changed words '+str(n))
        if n==82703:
            # Two full Japanese rows wrap automatically on the cartridge.
            j=[k for i,k in enumerate(j)if k!='*newline'or j[i-1][-2:]not in ('公が','んし')]
        jp[n]=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols([k for k in j if not k.startswith(';')]))
    check(cart[0x3b9b2e:0x3b9b6f]==jp[82770]+h('2b20')+jp[82774]+h('2a28')+jp[82780]+h('2b202a480003804d001720'),
          'Changed refusal')
    check(jp[82460]==jp[82450].replace(h('55f8'),h('55f820b7')),'Different party gate')
    expected=(h('4d')+jp[82439][:-1]+GATE+h('2c')+jp[82450][1:].replace(h('55f8'),h('55f80b74'))+
              MENU+jp[82471]+h('26')+jp[82473]+h('26')+jp[82475])
    check(cart[START:TAIL]==expected,'Changed prompt')
    check(cart[0x3b9a3d:0x3b9ae8]==h('4f1d')+jp[82703],'Changed explanation')


def event(cart,registration=False):
    check(r.sha(cart)==parent.SHA,'Expected Fuchsia')
    source(cart)
    edits,events,marks,paths,waits=[],{},[],{},{}
    free=p.free(parent.f.n.read())
    for n,(first,stop)in SPACE.items():
        if n==0x5cc and not registration:
            continue
        check(any(a<=first<stop<=b for a,b in free) and cart[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],'Occupied gap')
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Existing selector')
        data=bytearray()
        def pc():
            return first+len(data)
        def emit(line):
            paths[line]=[]
            waits[line]=[]
            limit=13 if n==0x5cf else 8
            for i,rows in enumerate(PAGES[line]):
                if i:
                    data.extend(h('2c24' if line==82770 else '2c4f40'))
                for j,text in enumerate(rows):
                    if j:
                        data.append(0x24)
                    count=(f.batch.width(text)+15)//16
                    for block in parent.f.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=limit):
                        marks.append(pc())
                        paths[line].append(pc())
                        data.extend(block)
                waits[line].append(pc())
        if n==0x5cf:
            data.extend(h('4f1d'))
            emit(82703)
        elif n==0x5d2:
            emit(82770)
            data.extend(h('2b204f40'))
            emit(82774)
            data.extend(h('2c2a28'))
            emit(82780)
            data.extend(h('2b1d2a480003804d001720'))
        else:
            data.append(0x4d)
            emit(82439)
            data.extend(GATE)
            waits[82439][0]=pc()
            data.extend(h('2c4f40')+COUNT+h('4e024e00'))
            solo=len(data)
            emit(82450)
            data.extend(h('4e00'))
            party=len(data)
            emit(82460)
            check(max(party-solo,len(data)-party)<=255,'Branch overflow')
            data[solo-1]=party-solo
            data[party-1]=len(data)-party
            waits[82450][0]=pc()
            data.extend(h('2c')+MENU)
            emit(82471)
            data.extend(h('2426'))
            emit(82473)
            data.extend(h('2426'))
            emit(82475)
            data.extend(h('4e0150'))
            data.extend(cart[TAIL:END])
        check(pc()<stop,'No room for tournament '+str(pc()-stop))
        events[n]=(first,pc())
        data.append(0)
        bits=bytearray((len(data)+7)//8)
        at=p.LOW+(first-0x750000)//8
        for m in marks:
            if first<=m<pc():
                bits[(m-first)//8]|=1<<(m%8)
        check(cart[at:at+len(bits)]==bytes(len(bits)),'Used bitmap')
        edits.extend([(first,bytes(data)),(at,bytes(bits)),(f.slot(n),f.event_direct.SLOT.pack(first&65535,0x75,events[n][1]&65535))])
    return dict(events=events,marks=marks,waits=waits,paths=paths,edits=edits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
