"""Seven alternate visitors to Muse’s house on Nigella."""
from . import foxglove_visitors as v, nigella, cress
from .remaster import check
from contextlib import closing
import sqlite3
import re
import json

g,r,f,h=v.g,v.r,v.f,v.h
ROOT=g.ROOT/'visitors'
PARENT='d5c3071fa311d3a951a8bc72eaac2cc1a0e08eb3a35b474a9e37e38995e8284a'
FIRST,STOP=0x4ff5a8,0x4ffd18
ROLES=(0,2,3,4,5,6,7)
SLOT=(0,3,5,4,2,1,7,6)
PROMPT=('what are you','doing here?')
READER={
    0x3cded8:'33a923b82e5933a9674e02c62e79c62e',
    0x3cd9cd:'33a9470b8c33a9224e024e0369c22e7dc2',
    0x3cd9de:'6933a956752e33a9442e2ec55d'}


def title(role):
    return {2:'Lord ',7:'Lady '}.get(role,'')+'@,'


def source(base):
    for pc,raw in READER.items():
        check(base[pc:pc+len(h(raw))]==h(raw),'Wrong Japanese pronoun')
    check(base[0x3b7523:0x3b753d]==h('39003335cc4e024e01ed3336cc4e024e01ed2465c05a5a9eeb2c')
          and base[0x3b753d:0x3b7556]==h('2a28216d520be420d87c2462595b5e6324727681600b8be72c'),'Wrong original answer')
    check(r.sha(base[0x67a230:0x67a380])=='2814213c0b314d2dd8da6bf0aeabd440c2e78b432264bd826028d6dbf52b10a7'
          and r.sha(base[0x69a600:0x69a640])=='17bb66f6225c92498ade01eac14ed3cc2b34e9475356be7f883cdf7473721025',
          'Changed leader reader')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (66671,66722) order by line').fetchall()
        rev=f.sfc.reverse({h(k):val for k,val in db.execute('select code,glyph from glyphs')})
    check([n for n,j,e in rows]==[66671,66722],'Missing visitor')
    rev.update({'*member $00':h('3900'),'へ':h('9e')})
    pages={}
    for n,j,e in rows:
        ja,en=json.loads(j),json.loads(e)
        for role,name in zip(f.SPEAKERS,f.HEROES):
            if role==1:
                continue
            def part(seq):
                return seq[seq.index('*'+name)+1:seq.index('*end'+name)]
            jp=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(part(ja)))
            text=''.join('@'if x=='*member $00'else x for x in part(en)).replace('*newline',' ')
            if n==66671:
                check(jp==h('3900'+('ed'if role in (2,7)else'')+'2465c05a5a9eeb')and
                      text==' '.join((title(role),*PROMPT)),'Wrong question')
            else:
                raw=base[0x3b753f:0x3b7555]
                raw=raw.replace(h('0be4'),h('b8'if role in (2,3)else'5979c6'if role in (6,7)else'59c6'))
                raw=raw.replace(h('0b8b'),h(['7dc2','','69c2','7dc2','69','6975','6975','69c55d'][role]))
                check(jp==raw,'Wrong apology '+name)
                parts=[s.strip()for s in text.split('*pause')if s.strip()]
                pages[role]=tuple(f.wrap(s,role==4)for s in parts)
                check([' '.join(p)for p in pages[role]]==parts,'Changed apology')
    return pages


def event(base):
    check(r.sha(base)==PARENT,'Expected Nigella')
    pages=source(base)
    tail=v.event(g.a.read())
    # The two closing speeches and both paths to 554 remain common.
    common=dict(tail['edits'])[v.FIRST][0x7556-0x750a:-1]
    data=bytearray(base[0x3b750a:0x3b7523])
    marks,pauses,paths,names=[],{}, {},{}
    def pc():
        return FIRST+len(data)
    def emit(row):
        width=max(f.batch.width(row.replace('@',name))for name in (*cress.NAMES,'WWWWWWWW'))
        if '@'in row:
            check(width<=128,'Name too wide')
            template=bytes(255 if c=='@'else 128+f.batch.CODES[c]for c in row)
            for i in range((width+15)//16):
                marks.append(pc())
                data.extend(bytes([0x50+i,0xff])+template)
        else:
            raw=h(f.batch.pack(row,14)['encoded'])
            marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
            data.extend(raw)
    def branch(flag,value):
        data.extend([0x33,flag,17*value,0x4e,2,0x4e,0])
        return len(data)-1
    def done(idx):
        count=len(data)-idx-1
        check(0<count<256,'Long skip')
        data[idx]=count
    exits=[]
    for role,flag in ((2,0x35),(7,0x36),(0,None)):
        if flag:
            i=branch(flag,12)
        pos=len(marks)
        emit(title(role))
        names[role]=marks[pos:]
        if flag:
            data.extend(h('4e00'))
            exits.append(len(data)-1)
            done(i)
    for i in exits:
        done(i)
    for row in PROMPT:
        data.append(0x24)
        emit(row)
    question=pc()
    data.extend(h('2c2a'))
    for role in ROLES:
        i=branch(0xa9,role)
        if role==4:
            data.extend(h('4f1d'))
        data.append(0x28)
        start=len(marks)
        pauses[role]=[]
        for j,page in enumerate(pages[role]):
            if j:
                data.extend(h('4f40'))
            for k,row in enumerate(page):
                if k:
                    data.append(0x24)
                emit(row)
            pauses[role].append(pc())
            data.append(0x2c)
        paths[role]=marks[start:]
        done(i)
    # Thomas never takes the alternate answer on the normal route.
    i=branch(0xa9,1)
    data.extend(base[0x3b753e:0x3b7556])
    done(i)
    offset=pc()-v.FIRST-(0x7556-0x750a)
    marks.extend(offset+t for t in tail['marks'])
    ending=[offset+t for t in tail['pauses']]
    data.extend(common)
    check(pc()<STOP,'Too long '+str(pc()-STOP))
    return g.a.finish(base,0x553,FIRST,data,marks,pauses=pauses,ending=ending,question=question,
                      paths=paths,names=names,pages=pages)


def build(b):
    return g.p.q.yew.join(b,b,event(b)['edits'])
