"""Freesia. Grouped remaster dialogue on Katarina's walk through Yarmouth."""
from contextlib import closing
import json
import re
import sqlite3

from . import azalea, batch, event_direct, sfc, yew
from .remaster import check

r,h=azalea.r,bytes.fromhex
ROOT=r.WORK/'freesia'
PARENT='41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197'
BIT=0x414000
# The new scripts leave the earlier 631 intact, behind its redirected slot.
REGIONS=((0x425490,0x425a40,'f6e95c79a1a758e37989ca03fc0ca39ffa3a02cbc055ed4d5b52ac6bae848e56'),
         (0x425ba0,0x426000,'a938343108073dcfff73fea4cd4dc9b48d4fd74ac92ef363f30f100f22066e15'),
         (0x421870,0x421be0,'ce713c1db824845ef0f89ec19f8e6ae90a9507e2f929a8c482f8ec7d1c08507b'),
         (0x4250e0,0x425480,'a18964f19e95177428bec234099e2933cf63ae771639ce4d61eeb4d639ebf2eb'))
NATIVE={0x630:(0x3bb07c,0x3bb1ff),0x631:(0x3bb1ff,0x3bb311),0x633:(0x3bb321,0x3bb4fb),
        0xbc3:(0x3cdcd0,0x3cdce7),0xbc4:(0x3cdce7,0x3cdcf9),0xbc8:(0x3cdd29,0x3cdd59),0xbc9:(0x3cdd59,0x3cdd69)}
HEROES=('julian','thomas','mikhail','khalid','sarah','ellen','monica','catalina')
SPEAKERS=(0,1,2,3,4,5,7,6)  # Steam tag order to the original A9 field value.
CHOICE=tuple(range(79418,79440,3))
LAUGHS=(79459,79463,79467,79471)
RECORDS={0x630:(79169,79186,79198,79234,79241,79254,79256),
         0x631:(79295,79305,79321,79329,79342,79348,79354,79361),
         0x633:(79395,79405,*CHOICE,79442,*LAUGHS,79475,79495,79507,79520,79532,79538,79550),
         0xbc3:(37310,),0xbc4:(37315,),0xbc8:(37349,),0xbc9:(37349,)}
INHERITED=(79295,79305,79321,79348)
LINES=sorted({n for group in RECORDS.values()for n in group})
WIDE=(79169,79186,79198,79405,79475,79495,79520)


def parent():
    data=(azalea.FINAL/'test.sfc').read_bytes()
    check(r.sha(data)==PARENT,'Expected verified Azalea')
    return data


def slot(n):
    return 0x410000+5*n


def guard(base):
    stock=r.rom_bytes()
    check(base[0x384e58:0x384e5e]==h('100306301005') and base[0x384f43:0x384f46]==h('0632ff'),
          'Changed house or port entry')
    check(base[0x3bb07c:0x3bb4fb]==stock[0x3bb07c:0x3bb4fb]and
          r.sha(base[0x3bb07c:0x3bb4fb])=='27cec57cfab1bfd4a41b2e7f411503cb13f3d8b1cffd27a96b18d2a145606ec0'and
          r.sha(base[0x4275bd:0x427796])=='e61c8f541a9d385c86e93e49921976b74a16d962c5cfe392d1118d4f6c93ee0e',
          'Changed Yarmouth text')
    check(base[0x3cd871:0x3cd88d]==h('33a967ef2e33a9554e024e0451605c2e33a922ef2e33a944ef2e86ab') and
          base[0x3cdadf:0x3cdb00]==h('33a9014e024e0378752e33a9234e024e0378c12e33a9464e024e03787b2e6e5d7b') and
          base[0x3bb384:0x3bb38c]==h('0b75b8fb630b9eea') and
          r.sha(base[0x3cdcd0:0x3cdd69])=='e185b7587589ad149329625115ccfa76eb9079775b53e45670d5a60c8a5eb0b3',
          'Changed pronoun, verb or response script')
    scripts={k:(lo,hi)for k,_,lo,hi in sfc.event_ranges(stock)}
    for n,(lo,hi)in NATIVE.items():
        check(scripts[n]==(lo,hi),'Changed original boundaries')
        old=event_direct.SLOT.pack(0x75bd,0x42,0x7796)if n==0x631 else bytes(5)
        check(base[slot(n):slot(n)+5]==old and base[lo:hi]==stock[lo:hi],'Different original '+hex(n))
    for lo,hi,digest in REGIONS:
        mask=BIT+(lo-0x420000)//8
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000] and
              r.sha(base[lo:hi])==digest and not any(base[mask:mask+(hi-lo)//8]),'Occupied region '+hex(lo))
    for n in range(3072):
        start,bank,end=event_direct.SLOT.unpack_from(base,slot(n))
        check(bank!=0x42 or all(end<lo%65536 or start>=hi%65536 for lo,hi,_ in REGIONS),'Event overlap')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x42))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi,_ in REGIONS),'Long reference')


def wrap(text,wide=False):
    """Minimize raggedness at the smallest safe row count in an existing window."""
    width,height=(208,4)if wide else(128,3)
    words=text.split()
    best={0:(0,())}
    for end in range(1,len(words)+1):
        options=[]
        for start in range(end):
            row=' '.join(words[start:end])
            size=batch.width(row)
            if size<=width and start in best:
                cost,rows=best[start]
                options.append((cost+width**2+(width-size)**2,(*rows,row)))
        if options:
            best[end]=min(options)
    check(len(words)in best and 0<len(best[len(words)][1])<=height,'Too long for native box '+text)
    return best[len(words)][1]


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in ('+
                        ','.join('?'for n in LINES)+') order by line',LINES).fetchall()
        rev=sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev.update({'へ':h('9e'),'一':h('e5')})
    check([n for n,j,e in rows]==LINES,'Missing records')
    check(r.sha(json.dumps(rows,separators=(',',':')).encode())==
          '5c10fed79159498e952d7aacd9dfb8b540738e8063e75a5cf3adfd795ecdaa75','Changed remaster source')
    pages,offsets,voices={},{},{}
    for n,j,e in rows:
        jp,en=json.loads(j),json.loads(e)
        def encode(tokens):
            return b''.join(sfc.control(x)or rev[x]for x in sfc.symbols(tokens))
        if n==37349:
            for i,hero in enumerate(HEROES):
                tags=('*'+hero,'*end'+hero)
                def segment(t):
                    return t[t.index(tags[0])+1:t.index(tags[1])]
                words=segment(en)
                check(words[:3]==['Robin...','*pause','*newline'] and len(words)==4,'Changed question')
                voices[SPEAKERS[i]]=wrap(words[3])
                native=encode(segment(jp))
                check(native==h('acdbaee9e92c24'+('c279c2eb','f2fdc2eb','f2fdc2eb','f2fdc2eb',
                                                 'c279c27a53eb','c279565c76eb','f2fd565c76eb','f2fd565c76eb')[i]),
                      'Different original question')
            continue
        if n in CHOICE:
            i=CHOICE.index(n)
            raw=encode([jp[0]])
            check(raw==h(('86ab','86ab','ef','86ab','ef','51605c','ef','ef')[i]+'b8fb63'+
                         ('7875','7875','78c1','78c1','787b','787b','6e5d7b','787b')[i]+'ea'),
                  'Changed original option')
            check(en[1]=='*end'+HEROES[i]and len(en[0]) and batch.width(en[0])<=128,'Changed voice')
            pages[n]=((en[0],),)
            continue
        raw=encode(jp)
        if n==79186:
            raw=raw.replace(h('76e8245a'),h('76e85a'))
        if n in LAUGHS:
            at=(0x3bb3aa,0x3bb3b5,0x3bb3c0,0x3bb3cb)[LAUGHS.index(n)]
            check(base[at:at+len(raw)]==raw and en[0]=='Ha ','Changed laughter')
        else:
            lo,hi=NATIVE[next(k for k,v in RECORDS.items()if n in v)]
            check(base.count(raw,lo,hi)==1,'Different source '+str(n))
            at=base.index(raw,lo,hi)
            text=''.join(en).replace('*newline',' ')
            pages[n]=tuple(wrap(s,n in WIDE)for s in text.split('*pause')if s.strip())
            if n==37315:
                pages[n]=(tuple(t.strip() for t in en if t!="*newline"),)
        offsets[n]=(at,at+len(raw))
    return offsets,pages,voices


def event(base,*,compact=False):
    guard(base)
    offsets,pages,voices=source(base)
    marks,edits,events,pauses,menus=[],[],{},[],[]
    paths={}
    def pc():
        return start+len(data)
    def block(v):
        check(0x50<=v[0]<=0x5f,'Wrong block')
        marks.append(pc())
        data.extend(v)
    def emit(rows):
        for j,row in enumerate(rows):
            if j:
                data.append(0x24)
            raw=h(batch.pack(row,14)['encoded'])
            for m in re.finditer(rb'[\x50-\x5f][\x80-\xff]*',raw):
                block(m[0])
    def skip_to(here):
        length=len(data)-here
        check(0<length<256,'Oversized jump')
        data[here-1]=length
    def conditional(role,rows,kind):
        # 33 A9 rr runs the first skip when the speaker matches.
        data.extend([0x33,0xa9,role*17,0x4e,2,0x4e,0])
        branch=len(data)
        at=len(marks)
        emit(rows)
        paths[kind,role]=marks[at:]
        skip_to(branch)
    def pause():
        pauses.append(pc())
        data.append(0x2c)
    def body(n):
        # Preserve the empty first row on the plea and the original two-line menu.
        # Each Steam pause in Robin's reassurance gets its own advance.
        for j,rows in enumerate(pages[n]):
            if j:
                data.extend(h('4f40'))
            if n==79234:
                data.append(0x24)
            if n==79361:
                data.extend(h('4f40'))
            emit(rows)
            if n==79254:
                data.append(0x24)
            elif n not in (79256,79442,37310,37315):
                pause()
                if n==79354:
                    data.append(0x24)
    for (start,stop,_),group in zip(REGIONS,[(0x633,),(0x630,),(0x631,),(0xbc3,0xbc4,0xbc8,0xbc9)]):
        data=bytearray()
        first=len(marks)
        for k in group:
            lo,hi=NATIVE[k]
            begin=pc()
            if k in (0xbc8,0xbc9):
                if k==0xbc8:
                    data.extend(h('4b0028'))
                    emit(('Robin...',))
                    pause()
                    data.extend(h('2433a9130bc933a9670bc9'))
                for role in ((0,4,5)if k==0xbc8 else(1,2,3,6,7)):
                    conditional(role,voices[role],'reply')
            else:
                for n in RECORDS[k]:
                    if n in CHOICE:
                        if n==CHOICE[0]:
                            data.extend(base[lo:0x3bb384])
                            check(data[-1]==0x26,'Wrong option')
                            for i,v in enumerate(CHOICE):
                                conditional(SPEAKERS[i],pages[v][0],'choice')
                            lo=0x3bb38c
                        continue
                    at,end=offsets[n]
                    check(lo<=at<end<=hi,'Changed order')
                    data.extend(base[lo:at])
                    if n in LAUGHS:
                        i=LAUGHS.index(n)
                        burst=list(batch.cartridge.encode_blocks('Ha Ha Ha Ha',5,batch.FONT,limit=8))
                        if compact:
                            # Each beat must finish on a block boundary. Reduce only the three gaps.
                            burst=[bytes([value[0]+min(j,3)])+value[1:] for j,value in enumerate(burst)]
                            desired={(x+17*j,y)for j in range(4)
                                     for x,y in batch.latin.compose('Ha',batch.FONT)[0]}
                            check(batch.decode(b''.join(burst))==(desired,5),'Wrong laughter spacing')
                        block(burst[i])
                        if i==3:
                            block(burst[-1])
                            data.append(0x24)
                    else:
                        body(n)
                        if n in (79256,79442):
                            menus.append(pc())
                    lo=end
                data.extend(base[lo:hi])
            events[k]=(begin,pc())
            edits.append((slot(k),event_direct.SLOT.pack(begin&65535,0x42,pc()&65535)))
            data.append(0)
        check(pc()<=stop,f'Overflow {start:06x}..{pc():06x}')
        bits=bytearray((stop-start)//8)
        for pos in marks[first:]:
            bits[(pos-start)//8]|=1<<(pos%8)
        edits.extend([(start,bytes(data)),(BIT+(start-0x420000)//8,bytes(bits))])
    return dict(compact=compact,events=events,edits=edits,marks=marks,pauses=pauses,menus=menus,paths=paths,pages=pages,voices=voices)


def build(base,*,compact=False):
    return yew.join(base,base,event(base,compact=compact)['edits'])
