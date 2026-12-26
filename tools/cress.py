"""Kitchen staff, including the live party leader in the cook's reply."""
from contextlib import closing
import json
import re
import sqlite3
from . import yew,cress_run as run,name_entry
from .remaster import check

b=run.b
c,s,r=b.c,b.s,b.r
NATIVE={0x448:(0x3b1d93,0x3b1dbc),0x44d:(0x3b1e46,0x3b1e6d)}
REGIONS={0x448:(0x53e628,0x53e700,'66d0edef752e073df616a1ad9a54846d99946982ebf72e3f1a6dc085e6ebfb74'),
         0x44d:(0x53ce30,0x53ce90,'0392a118138c97a1e62538afba2683ce901e78cd4bb5f7a2bf345a6d0afb2fff')}
RECORDS=[52347,52419]
NAMES=('Julian','Ellen','Sarah','Thomas','Khalid','Mikhail','Monika','Katarina')
LINES={0x448:("I'll make sure there's","a little extra meat on your","plate, @."),
       0x44d:("Everybody's so finicky,","wouldn't you agree?")}
GATE=c.h('3335ac04503336ac04503337ac0450')
PREFIX={0x448:GATE+c.h('3330cc4e020450'),0x44d:GATE+c.h('4d')}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (?,?) order by line',RECORDS).fetchall()
        rev=s.c.t.sfc.reverse({c.h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        actors=db.execute("select slot,raw,unity_en from slots where category='characters' and slot<8 order by slot").fetchall()
    check(actors==[(i,base[0x3d1480+i*8:0x3d1488+i*8],v)for i,v in enumerate(NAMES)],'Different leader')
    check([n for n,_,_ in rows]==RECORDS,'Missing cook')
    rev['*member $00']=c.h('3900')
    for k,(n,j,e)in zip(NATIVE,rows):
        tokens=s.c.t.sfc.symbols([x for x in json.loads(j)if not x.startswith(';')])
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in tokens)
        text=''.join('@'if x=='*member $00'else x for x in json.loads(e))
        check(' '.join(LINES[k])==text and base[slice(*NATIVE[k])]==PREFIX[k]+raw,'Wrong kitchen line '+str(n))


def leader(base):
    check(r.sha(base[0x67a200:0x67a380])=='68385b5eedef7353b1fb635c1c3d7224a3480dd91e2568d11af1825b7834478f'and
          base[0x67a295:0x67a29f]==c.h('c9fe00d005a0000080c8')and not any(base[0x67a330:0x67a380]),
          'Different variable renderer')
    table=b''.join(bytes(s.a.batch.CODES[x]for x in name).ljust(8,b'\xff')for name in NAMES)
    check(len(table)==64 and base[0x69a600:0x69a640]==base[0x29a600:0x29a640]==r.rom_bytes()[0x29a600:0x29a640]
          and r.sha(base[0x69a600:0x69a640])=='d87e84d24631116f1b832c156e6275532f6f03640f8d03993ff0bd5fa2a0ef8b',
          'Occupied leader table')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x67\x69]))',base,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not (0x67a330<=addr<0x67a380 or 0x69a5f8<=addr<0x69a640),'Occupied leader reference')
    code=name_entry.assemble('cress_leader')
    check(len(code)<=0x50,'Leader renderer overflow')
    # BCC keeps every ordinary glyph on the same path. FE and FF use
    # the new entry with the zero flag from the original CMP #$00fe.
    return [(0x67a298,c.h('90054c30a3')),(0x67a330,code),(0x69a600,table)]


def event(base):
    c.guard_storage(base,NATIVE,REGIONS,'3efc','ba2da7f3816985669446d8f1b3d991fdd3b491a91705065e48b3f66535ef6804')
    source(base)
    marks,edits,events=[],leader(base),{}
    for k,(start,stop,_)in REGIONS.items():
        limit=14 if k==0x448 else 8
        data=bytearray(PREFIX[k])
        bits=bytearray((stop-start)//8)
        for i,line in enumerate(LINES[k]):
            if i:
                data.append(0x24)
            width=max(s.a.batch.width(line.replace('@',name))for name in (*NAMES,'WWWWWWWW'))
            count=(width+15)//16
            check(count<=limit,'Long kitchen line')
            if '@'in line:
                template=bytes(255 if x=='@'else 128+s.a.batch.CODES[x]for x in line)
                blocks=(bytes([0x50+j,0xff])+template for j in range(count))
            else:
                blocks=s.a.cartridge.encode_blocks(line,count,s.a.batch.FONT,limit=limit)
            for blob in blocks:
                check(len(data)+len(blob)<stop-start,'Kitchen overflow')
                bits[len(data)//8]|=1<<(len(data)%8)
                marks.append(start+len(data))
                data.extend(blob)
        end=start+len(data)
        events[k]=(start,end)
        edits.extend([(s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start&65535,0x53,end&65535)),
                      (start,bytes(data)+b'\0'),(s.p.BIT+(start-0x53b900)//8,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks)


def build(base):
    return yew.join(base,base,event(base)['edits'])
