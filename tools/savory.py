"""Ellen's decision at Thomas's table, with both sisters' replies."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import lovage_run as previous
from .remaster import check

s=previous.s
r,h=s.r,s.h
ROOT=r.WORK/'savory-loanne'
NATIVE={0x46b:(0x3b248e,0x3b25a4),0x46c:(0x3b25a4,0x3b264c),0x46d:(0x3b264c,0x3b26e5)}
REGIONS={0x46b:(0x53f830,0x53fb20,'89f2ccef90a010b21a0d43e9c72c1f2ce03d8ba928c2b4d43395d80813ff5833'),
         0x46d:(0x53ee80,0x53f064,'b740b76556a1af511a174ceb2205d2fadba9e3253ae790507334533ba4379a6b'),
         0x46c:(0x53f0e0,0x53f298,'b86e13be7a7bf74fbca335615dc0aff451a585f388cb788a1a50b5c5b94a71b4')}
# Rows within each manual page. English 49220 through 49232 share a timed phrase.
LINES={
 49077:(('@,','I intend to go','to Pidona.'),),
 49088:(('I see...', "We're gonna miss ya."),),
 49093:(('Actually, Sarah','said she wanted to','come too.'),('What do you think?',)),
 49114:(("I'd like to see Pidona.",'Please, Sis, please!'),),
 49126:(("You can't!",),),49128:(('All right.',),),
 49142:(("Why don't you come too,",'@?'),),
 49151:(("Yeah, Sis...let's go","together! Please!"),),
 49159:(("Oh, all right. Guess","that'll work."),),
 49167:(("Let's board the ship","for Pidona in Myules."),),
 49197:(("You'll only be makin'","trouble for Tom."),),
 49206:(("No I won't!",),('I can help him just fine',),('without you','bossing me around!')),
 49220:(("Is that so? You've","become... quite the","grown up ...haven't you?"),("Fine. Leave! Go to","Pidona or wherever!")),
 49261:(("You should","give her a chance."),('Get to know the',"young lady she's","blossoming into.")),
 49273:(("I'm sorry, Tom.","It's just...that was the first time","she's ever talked to me like that."),("I guess I just","kinda lost it...")),
 49285:(("I can look after Sarah","for you, okay?"),),
 49290:(("Countin' on you.","And thanks."),("Take care, Tom.",))}
RANGES={49077:(0x2494,0x24a8),49088:(0x24a9,0x24b8),49093:(0x24b9,0x24dc),49114:(0x24ee,0x2508),
        49126:(0x250b,0x2510),49128:(0x2511,0x2517),49142:(0x2534,0x2544),49151:(0x2548,0x2560),
        49159:(0x2561,0x256e),49167:(0x2573,0x2587),49197:(0x25a7,0x25c0),49206:(0x25c1,0x25f3),
        49220:(0x25f4,0x2601),49224:(0x2603,0x2604),49226:(0x2606,0x2607),49228:(0x2609,0x260a),
        49230:(0x260c,0x260d),49232:(0x260f,0x2629),49261:(0x264d,0x2669),49273:(0x266c,0x26a6),
        49285:(0x26a7,0x26c2),49290:(0x26c3,0x26d6)}
# The two isolated Steam spaces are part of the sentence, not separate translations.
SPACES=(49224,49228)
RECORDS=[n for n in RANGES if n not in SPACES]


def parent():
    base=(previous.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==previous.SHA,'Changed Lovage')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 49077 and 49290 order by line').fetchall()
        rev=s.c.t.sfc.reverse({h(x):v for x,v in db.execute('select code,glyph from glyphs')})
        slots=db.execute("select slot,raw,unity_en from slots where category='characters' and slot in (1,2) order by slot").fetchall()
        places=db.execute("select slot,raw,unity_en from slots where category='places' and slot in (0,9) order by slot").fetchall()
    check(slots==[(i,base[0x3d1480+8*i:0x3d1488+8*i],actor)for i,actor in ((1,'Ellen'),(2,'Sarah'))]
          and places==[(i,base[0x3d1dc0+10*i:0x3d1dca+10*i],place)for i,place in ((0,'Pidona'),(9,'Myules'))],
          'Changed actor or place')
    rev.update({'*member $00':h('3900'),'一':h('e5'),'へ':h('9e'),'*NPCname $02':h('4a02'),
                **{f'*place ${i:02x}':bytes([0x3b,i])for i,_,_ in places}})
    enmap={'*member $00':'@','*NPCname $02':'Sarah','*newline':' ',**{f'*place ${i:02x}':v for i,_,v in places}}
    check([n for n,_,_ in rows]==list(RANGES),'Changed source list')
    english={}
    for n,j,e in rows:
        lo,hi=RANGES[n]
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in s.c.t.sfc.symbols(json.loads(j)))
        check(raw==base[0x3b0000+lo:0x3b0000+hi],'Changed SFC line '+str(n))
        text=''.join(enmap.get(x,x)for x in json.loads(e))
        check((not text.strip())==(n in SPACES),'Changed timed spaces')
        key=49220 if 49220<=n<=49232 else n
        english[key]=english.get(key,'')+text
    for n,text in english.items():
        pages=[' '.join(row)for row in LINES[n]]
        if n==49206:
            pages=[pages[0],' '.join(pages[1:])]
        parts=[' '.join(p.split())for p in text.split('*pause')if p.strip()]
        check(parts==pages,'Changed Steam line '+str(n)+repr(parts))


def guard(base):
    stock=r.rom_bytes()
    check(base[0x67a50a:0x67a50c]==h('48f7')and base[0x67a21c:0x67a220]==h('bf009869')and
          r.sha(base[s.p.BIT:s.p.BIT+0x900])=='7ae77b28f223731af4b1681772d85a745bf433c54d4e08917bb28d75fcbff50d',
          'Wrong marker dispatch')
    for n,(lo,hi)in NATIVE.items():
        slot=s.c.t.c.home.slot(n)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Changed native script')
    for start,stop,digest in REGIONS.values():
        check(r.sha(base[start:stop])==digest and
              base[start:stop]==base[start-0x400000:stop-0x400000]==stock[start-0x400000:stop-0x400000],
              'Occupied script storage')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        addr=int.from_bytes(m[1],'little')
        check(all(not start<=addr<stop for start,stop,_ in REGIONS.values()),'Occupied reference')
    for n in range(3072):
        lo,bank,hi=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check(bank!=0x53 or all(hi<start%65536 or lo>=stop%65536 for start,stop,_ in REGIONS.values()),'Event overlap')


def event(base):
    guard(base)
    source(base)
    edits,events,marks,waits,delays=[],{},[],{},[]
    def pc():
        return start+len(data)
    def native(lo,hi):
        data.extend(base[0x3b0000+lo:0x3b0000+hi])
    def block(blob):
        marks.append(pc())
        bits[len(data)//8]|=1<<(pc()%8)
        data.extend(blob)
    def draw(text,limit=8):
        size=(s.a.batch.width(text)+15)//16
        for blob in s.a.cartridge.encode_blocks(text,size,s.a.batch.FONT,limit=limit):
            block(blob)
    def named(text):
        idx=len(data)
        data.extend(h('4f5c010000'))
        draw(text.replace('@','Ellen'))
        data.extend(h('4e00'))
        branch=len(data)
        data[idx+3:idx+5]=bytes([branch-idx-5])*2
        for i in range((s.a.batch.width(text.replace('@','WWWWWWWW'))+15)//16):
            block(bytes([0x50+i,0xff,0xfe,128+s.a.batch.CODES[text[1]]]))
        data[branch-1]=len(data)-branch
    def emit(n):
        for page,lines in enumerate(LINES[n]):
            if page:
                data.append(0x24)
            for i,line in enumerate(lines):
                if i:
                    data.append(0x24)
                if line.startswith('@'):
                    named(line)
                elif n==49220 and not page and i:
                    size=(s.a.batch.width(line)+15)//16
                    for j,blob in enumerate(s.a.cartridge.encode_blocks(line,size,s.a.batch.FONT,limit=8)):
                        if (i,j)in ((1,3),(1,5),(2,0),(2,2),(2,3)):
                            delays.append(pc())
                            data.extend(h('2b08'))
                        block(blob)
                else:
                    draw(line,14 if n in (49273,49290)else 8)
            if n!=49126:
                waits[k].append(pc())
                data.append(0x31 if n==49128 else 0x2c)
    for k,(start,stop,_)in REGIONS.items():
        data,bits=bytearray(),bytearray((stop-start+7)//8)
        waits[k]=[]
        lo,hi=NATIVE[k]
        at=lo-0x3b0000
        for n,(first,last)in RANGES.items():
            if not at<=first<hi-0x3b0000:
                continue
            native(at,first)
            emit(n)
            at=RANGES[49232][1]if n==49220 else last+int(n==49128)
            if n==49126:
                data.append(0x24)
        native(at,hi-0x3b0000)
        check(pc()<stop,'Savory allocation '+hex(k)+' '+hex(pc()))
        events[k]=(start,pc())
        edits.extend([(s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start&65535,0x53,pc()&65535)),
                      (start,bytes(data)+b'\0'),(s.p.BIT+(start-0x53b900)//8,bytes(bits))])
    edits.append((0x67a50a,struct.pack('<H',max(hi for lo,hi in events.values())&65535)))
    return dict(events=events,marks=marks,waits=waits,edits=edits,delays=delays)


def build(base):
    return s.c.t.s.t.q.c.yew.join(base,base,event(base)['edits'])
