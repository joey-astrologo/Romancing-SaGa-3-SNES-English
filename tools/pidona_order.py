"""Cain's answer, Nora's options and the Pidona Divine Order scenes."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_workshop as w, quince as q
from .remaster import check

f,h,r=w.f,w.h,q.r
ROOT=r.WORK/'pidona-order'
PARENT='76f39297421f7dd07f1080915f02d048996daa01d1057d190bbe22ebb09bbafb'
CORRECTED='4c36eec3fc8471981a527ba56d72945331a9101adf4696eb508e51c65e4a9dcc'
GROUPS={
    (0x4d5800,0x4d5af8):(0x50b,),
    (0x4d5c10,0x4d5e48):(0x50d,0x50e,0x50f),
    (0x4d7968,0x4d8230):(0x510,),
    (0x4d9558,0x4d9a98):tuple(range(0x512,0x51a)),
}
SOURCES={
    64377:(0x5c5f,0x5c76),64383:(0x5c7c,0x5cc7),64415:(0x5ce6,0x5ced),64420:(0x5cee,0x5d00),
    64427:(0x5d01,0x5d06),64440:(0x5d1f,0x5d26),64442:(0x5d27,0x5d34),64444:(0x5d35,0x5d42),
    64446:(0x5d43,0x5d49),64477:(0x5d7b,0x5dc7),64491:(0x5dc9,0x5dd0),64538:(0x5e21,0x5e57),
    64550:(0x5e5b,0x5e6c),64559:(0x5e72,0x5eb2),64571:(0x5eb6,0x5ef2),64585:(0x5ef5,0x5efe),
    64611:(0x5f20,0x5f5a),64696:(0x5fe1,0x5feb),64703:(0x5feb,0x6000),64717:(0x6003,0x601e),
    64726:(0x601f,0x603a),64735:(0x603a,0x6056),64742:(0x6057,0x606f),64751:(0x606f,0x60ca),
    64772:(0x60d3,0x60eb),64810:(0x60ef,0x60fb)}
ROLES=(64491,64772)
WIDE=(64377,64383,64477,64538,64559,64571,64611,64751)
MENU=(64440,64442,64444,64446)


def parent():
    return q.legacy(q.p.read())


def source(cart):
    # The native split endings for 64491, 64585 and 64772 select Japanese
    # inflections. The Steam script supplies whole utterances per role.
    check(cart[0x3cde9a:0x3cdeb0]==h('20ce33a922632e8133a903602e632e33a9037a2e632e')
          and cart[0x3cd96f:0x3cd984]==h('33a9474e042110712e33a9564e042116682e211068')
          and cart[0x3cdf6f:0x3cdf81]==h('7333a9770bef7833a903c12e7b2e776e5d7b'),
          'Changed voice helper')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 64377 and 64810 order by line').fetchall()
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    rev.update({'べ':h('dd'),'与':h('220a'),'忘':h('2351'),'奥':h('22bb'),'へ':h('9e'),'一':h('e5')})
    check(r.sha(json.dumps(rows,separators=(',',':')).encode())==
          'a38c017a9c6f1eea226d4d842fcb80009db93fdd6d43983c8d16708872df89ae','Changed Steam source')
    pages,voices={},{}
    for n,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        if n==64623:
            check(ja==en==[';*pause'],'Changed blank')
            continue
        a,b=SOURCES[n]
        def voice(tokens,tag):
            return tokens[tokens.index('*'+tag)+1:tokens.index('*end'+tag)]
        def layout(cells):
            text=''.join(cells).replace('*newline',' ')
            if n==64751:
                text=text.replace('soon. ','soon.*pause')
            if n==64772:
                text=text.replace('! ','!*pause').replace('? ','?*pause')
            return tuple(f.wrap(line,n in WIDE)for line in text.split('*pause')if line.strip())
        if n in ROLES:
            for hero,role in zip(f.HEROES,f.SPEAKERS):
                tag=(hero if role<4 else 'female')if n==64491 else('male'if role<4 else hero)
                voices[n,role]=layout(voice(en,tag))
            ja=voice(ja,'julian'if n==64491 else'male')
        else:
            if n==64585:
                check(voice(en,'male')==voice(en,'female'),'Different voices')
                ja=voice(ja,'male')+['*pause']
                en=voice(en,'male')+['*pause']
            pages[n]=layout(en)
        raw=b''.join(f.sfc.control(k)or rev[k]for k in f.sfc.symbols(ja))
        if n in (64377,64383,64427,64696,64703,64751):
            raw=raw[:-1]
        if n==64383:
            raw=raw.replace(h('5b52e72c'),h('5b522c'))
        if n==64491:
            raw=raw[:4]+h('0bdeea')
        if n==64585:
            raw=raw[:-3]+h('0bdfea2c')
        if n==64772:
            raw=raw.replace(h('211071'),h('0b84')).replace(h('7378c1'),h('0bee'))
        check(cart[0x3b0000+a:0x3b0000+b].replace(b'$',b'')==raw.replace(b'$',b''),'Japanese mismatch '+str(n))
    return pages,voices


def event(base):
    check(r.sha(base)in (PARENT,CORRECTED),'Expected Quince')
    check(r.sha(base[0x426cee:0x426f82])=='cfdb9e4148fe39de846de6eaae1e49717564ad65bd237404574ea171223b8ea3',
          'Changed existing 64550 pilot')
    pages,voices=source(base)
    original=r.rom_bytes()
    native={n:(a,b)for n,_,a,b in list(f.sfc.event_ranges(original))[0x50b:0x51a]}
    check(base[0x3b5c55:0x3b60fb]==original[0x3b5c55:0x3b60fb]and
          r.sha(base[0x3b5c55:0x3b60fb])=='b9d6cffe8d6547b8191cb1ddefe2fff40273483356f3989dbebd44274c0d311b',
          'Changed dialogue')
    prim=q.p.read()
    avail=q.free(prim)
    marks,events,pauses,edits,paths=[],{},[],[],{}
    def pc():
        return start+len(data)
    def pause():
        pauses.append((line,pc()))
        data.append(0x2c)
    def say(blocks,wait=False):
        for i,page in enumerate(blocks):
            if i:
                data.extend(h('4f40'))
            for j,row in enumerate(page):
                if j or line==64810:
                    data.append(0x24)
                if line==64810:
                    row=' '*round((144-f.batch.width(row))/8)+row
                raw=h(f.batch.pack(row,14)['encoded'])
                marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                data.extend(raw)
            if i+1<len(blocks)or wait:
                pause()
    for (start,stop),ids in GROUPS.items():
        check((start,stop)in avail and base[start:stop]==original[start-0x400000:stop-0x400000],
              'Occupied Quince interval')
        data=bytearray()
        first=len(marks)
        for n in ids:
            slot=f.slot(n)
            expected=h('ee6c42826f')if n==0x510 else bytes(5)
            check(base[slot:slot+5]==expected,'Changed event slot '+hex(n))
            lo,hi=native[n]
            begin=pc()
            for line,(a,b)in SOURCES.items():
                left,right=0x3b0000+a,0x3b0000+b
                if not lo<=left<right<=hi:
                    continue
                data.extend(base[lo:left])
                if line==64383:
                    data.extend(h('4f40'))
                if line in ROLES:
                    ranges=[(0,0),(1,1),(2,2),(3,3),(4,7)]if line==64491 else [(0,3)]+[(i,i)for i in range(4,8)]
                    for low,high in ranges:
                        data.extend([0x33,0xa9,low*16+high,0x4e,2,0x4e,0])
                        here=len(data)
                        at=len(marks)
                        say(voices[line,low])
                        check(0<len(data)-here<256,'Jump too long')
                        data[here-1]=len(data)-here
                        for role in range(low,high+1):
                            check(voices[line,role]==voices[line,low],'Different voices')
                            paths[line,role]=marks[at:]
                else:
                    say(pages[line],line in (64538,64550,64559,64571,64585,64611))
                    if line in MENU[:-1]:
                        data.append(0x24)
                lo=right
            data.extend(base[lo:hi])
            events[n]=(begin,pc())
            edits.append((slot,f.event_direct.SLOT.pack(begin&65535,0x4d,pc()&65535)))
            data.append(0)
        check(pc()<=stop,f'Group {ids[0]:03X} overflow by {pc()-stop}')
        bits=bytearray((len(data)+7)//8)
        for pos in marks[first:]:
            bits[(pos-start)//8]|=1<<(pos%8)
        table=q.TABLE+(start-q.FIRST)//8
        check(not any(base[table:table+len(bits)]),'Bitmap already set')
        edits.extend([(start,bytes(data)),(table,bytes(bits))])
    return dict(marks=marks,events=events,pauses=pauses,edits=edits,paths=paths,pages=pages,voices=voices)


def build(base):
    return q.yew.join(base,base,event(base)['edits'])
