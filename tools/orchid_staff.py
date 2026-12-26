"""Palace staff on the verified Anemone image. No reader or graphics edits."""
from contextlib import closing
import json
import sqlite3
import re
from . import anemone as a, primula as p, cress, cartridge
from .remaster import check

f,r,h=a.f,a.r,a.h
ROOT=r.WORK/'orchid/staff'
PARENT='b23a108e345b3c130f002abeafced23eac9b0f2ffb73d6f896ba95a59c440be1'
GROUPS=((0x4fad50,0x4faf58,(0x446,)),(0x4fb088,0x4fb1f8,(0x447,)),(0x4fb210,0x4fb340,(0x444,0x445,0x44e,0x450)),
        (0x4fb610,0x4fbaf8,(0x449,0x44a)))
PAGES={
 52270:(('Atten-hut!',),),
 52274:(('Good day to you.',),),
 52289:(("You've caused quite the stir",'among the ladies of','the palace, @.'),('Mayhaps you possess something',),
        ('that the other men at','the palace do not?',)),
 52313:(("I'm curious...",),('Do you like women who are spirited','or those who are demure?')),
 52324:(('I like a lively girl.',),),
 52326:(('I prefer a modest lady.',),),
 52328:(("I can't really choose...",),),
 52332:(('An unexpected response!',),),
 52365:(('Be loyal and work hard.',"That's always been",'my motto.'),),
 52372:(('Loanne is a nation','that must grow','to prosper!'),),
 52431:(("What d'ya want?","I'm takin' my break!"),),
 52454:(('Good morning!',),),
}
RECORDS=tuple(PAGES)
LINES={0x444:[52270],0x445:[52274],0x446:[52289],0x447:[52313,52324,52326,52328,52332],
       0x449:[52365],0x44a:[52372],0x44e:[52431],0x450:[52454]}
GATE=cress.GATE
DEFAULT=GATE+h('3330cc4e020450')
PREFIX={0x444:h('4f1b'),0x445:h('4d'),0x446:DEFAULT,0x447:DEFAULT,
        0x449:h('3335ac044a')+DEFAULT[5:]+h('4d'),0x44a:h('4d'),0x44e:GATE+h('4d'),0x450:h('4d')}


def source(cart):
    native={n:cart[u:v]for n,_,u,v in f.sfc.event_ranges(r.rom_bytes())if n in LINES}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'敬':h('23e4'),'注':h('2347'),'的':h('2239'),'一':h('e5'),'番':h('2222'),
                    '展':h('231c'),'*member $00':h('3900')})
        ja={}
        for n,pages in PAGES.items():
            jp,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            ja[n]=b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols([v for v in jp if not v.startswith(';')]))
            text=''.join('@'if word=='*member $00'else word for word in en).replace('*newline',' ')
            check([line.strip()for line in text.split('*pause')if line.strip()]==[' '.join(rows)for rows in pages],
                  'Different Steam text '+str(n))
    for n,lines in LINES.items():
        data=ja[lines[0]]
        if n==0x446:
            data=data.replace(h('e7245a5a'),h('e75a5a'))
        if n==0x447:
            data+=h('4d282526')+ja[52324]+h('26')+ja[52326]+h('26')+ja[52328]+h('312a2a')+ja[52332]
        check(native[n]==PREFIX[n]+data,'Different Japanese event '+hex(n))
    for pos,raw in ((0x3828f9,'4004'),(0x382b3e,'4b04'),(0x382bbb,'4e04'),
                    (0x382bfd,'4904'),(0x382d21,'4604'),(0x382d29,'4704')):
        check(cart[pos:pos+2]==h(raw),'Changed staff trigger')
    check(r.sha(cart[0x67a230:0x67a380])=='2814213c0b314d2dd8da6bf0aeabd440c2e78b432264bd826028d6dbf52b10a7'
          and r.sha(cart[0x69a600:0x69a640])=='17bb66f6225c92498ade01eac14ed3cc2b34e9475356be7f883cdf7473721025',
          'Changed live leader reader')
    return native


def event(base):
    check(r.sha(base)==PARENT,'Expected Anemone')
    source(base)
    edits,marks,events,positions=[],[],{},{}
    for first,stop,group in GROUPS:
        data=bytearray()
        def pc():
            return first+len(data)
        def draw(rows,limit):
            for i,text in enumerate(rows):
                if i:
                    data.append(0x24)
                width=max(f.batch.width(text.replace('@',who))for who in (*cress.NAMES,'WWWWWWWW'))
                count=(width+15)//16
                check(count<=limit,'Too wide '+text)
                if '@'in text:
                    template=bytes(255 if x=='@'else 128+f.batch.CODES[x]for x in text)
                    blocks=[bytes([0x50+j,0xff])+template for j in range(count)]
                else:
                    blocks=cartridge.encode_blocks(text,count,f.batch.FONT,limit=limit)
                for block in blocks:
                    marks.append(pc())
                    data.extend(block)
        for n in group:
            check(base[f.slot(n):f.slot(n)+5]==bytes(5),'Taken event')
            lo=pc()
            data.extend(PREFIX[n])
            for line in LINES[n]:
                positions[line]=[]
                if line in (52324,52326,52328):
                    data.extend(h('4d282526'if line==52324 else'2426'))
                elif line==52332:
                    data.extend(h('312a2a'))
                for z,rows in enumerate(PAGES[line]):
                    if z:
                        data.extend(h('2c4f40'))
                    positions[line].append(pc())
                    if n==0x444:
                        rows=('     '+rows[0],)
                    draw(rows,6 if n==0x444 else 13 if n==0x446 or line in (52313,52332) else 8)
            events[n]=lo,pc()
            edits.append((f.slot(n),f.event_direct.SLOT.pack(lo&65535,0x4f,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Exceeded script space '+hex(first))
        bits=bytearray((len(data)+7)//8)
        for pos in marks:
            if first<=pos<pc():
                bits[(pos-first)//8]|=1<<(pos%8)
        edits.extend([(first,bytes(data)),(p.TABLE+(first-p.FIRST)//8,bytes(bits))])
    info=dict(edits=sorted(edits),events=events,marks=marks,positions=positions)
    p.validate_layer(base,info)
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x4f\x74]))',base,re.S):
        pc=int.from_bytes(m[1],'little')
        check(not any(k-8<=pc<k+len(raw)+8 for k,raw in edits),'Existing staff reference')
    for n in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(base,f.slot(n))
        check(not any(bank==k>>16 and (bank<<16|lo)<k+len(blob)and k<=(bank<<16|hi)for k,blob in edits
                      if k>=p.FIRST),'Occupied staff script')
    return info


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='6662288370438bfa2c357a4a825fbb32d9b6c9c7b675371b038fe70754fc2806'
FINAL=ROOT/'paired'


def replay(root=FINAL):
    from . import orchid_staff_run as run, primula_probe as probe, quince_run
    cart=build(a.read())
    check(r.sha(cart)==SHA,'Changed court image')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    info=probe.s.event(probe.s.parent())
    probe.record(root,cart,info)
    quince_run.k.directory_trial.sweep(root,cart,[],direct=True)
    run.record(root,cart,base=a.read())
    run.phase(root,a.read())
