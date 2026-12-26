"""The message about Mitch and the search in the Archfiend Palace."""
from contextlib import closing
import json
import re
import sqlite3
from . import anemone as a, primula as p
from .remaster import check

f,r,h=a.f,a.r,a.h
ROOT=r.WORK/'foxglove'
FIRST,STOP=0x4f9008,0x4f9770
SOURCES={66819:(0x7605,0x7641),66835:(0x7646,0x7650),66840:(0x7658,0x7669),
         66847:(0x766d,0x7671),66852:(0x7675,0x767a),66863:(0x768d,0x7692),
         66867:(0x769c,0x769d),66873:(0x76a4,0x76b2),66879:(0x76b5,0x76c2),
         66902:(0x76e8,0x76f2),66910:(0x76f9,0x771e),66932:(0x7741,0x775c),
         66949:(0x7769,0x7794),66954:(0x7796,0x7797)}
PAGES={
    66819:(('Lady Muse!','Mitch went missing!', "We couldn't find her! And then..."),
           ('And then Gon went to look','for her. And he went to look','in the Archfiend Palace!')),
    66835:(('The Archfiend Palace!?','Oh dear...'),),66840:(('Charl, please','go find Gon.'),),
    66847:(('Yes, Milady.',),),66852:(('Thank you for','your assistance.'),),
    66863:(('Waaah!',),),66867:(),
    66873:(('Mitch!','What happened?',"Where's Gon?"),),66879:(('I dunno!','Waaah!'),),
    66902:(('Mitch! Where','are you, Mitch?'),),
    66910:(('Archfiend Palace is crawling','with thieves, brigands, and more','than the occasional monster.'),),
    66932:(('Mitch!','Come out, come out,','wherever you are!'),("This isn't time",'for hide-and-seek!')),
    66949:(("If that wasn't enough, there",'have been recent sightings of','Divine Order acolytes scavenging',
            'around for hidden treasures.'),),66954:()}
PADS={66863:2,66879:5}
SKIP=h('4e0150')


def source(base):
    check(r.sha(base[0x3b75f6:0x3b77b2])=='4c5a0feaeb9a54b20872c6b78a954d6f8bdcdc1baa40979dccc0aeb2d2527afe'
          and r.sha(base[0x44729a:0x44749f])=='7de067d58c0a879880d82b8fdef698f9cc1a74dca7ee3ba8aaf905a9bfaf287e',
          'Changed source script')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 66819 and 66954 order by line').fetchall()
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev.update({'頃':h('22d6'),'へ':h('9e'),'徒':h('2190'),'隠':h('214e'),'財':h('219f'),'宝':h('212b'),'探':h('215f'),'回':h('2198')})
    check([n for n,j,e in rows]==list(PAGES),'Changed search lines')
    for n,j,e in rows:
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(json.loads(j)))
        if n==66949:
            raw=raw.replace(h('b82420b0'),h('b820b0'))
        lo,hi=SOURCES[n]
        check(base[0x3b0000+lo:0x3b0000+hi]==raw,'Japanese mismatch '+str(n)+' '+raw.hex())
        chunks=[' '.join(part.split())for part in ''.join(json.loads(e)).replace('*newline',' ').split('*pause')if part.strip()]
        check(chunks==[' '.join(page)for page in PAGES[n]],'English mismatch '+str(n))


def event(base):
    check(r.sha(base)==a.SHA,'Expected Anemone')
    source(base)
    slot=f.slot(0x554)
    check(base[slot:slot+5]==h('9a72449f74'),'Wrong earlier pilot')
    data=bytearray()
    marks,pauses,starts=[],[],{}
    pos=0x3b75f6
    def pc():
        return FIRST+len(data)
    def wait():
        pauses.append((n,pc()))
        data.append(0x2c)
    for n,(lo,hi)in SOURCES.items():
        data.extend(base[pos:0x3b0000+lo])
        starts[n]=pc()
        if n in (66910,66949):
            data.append(0x24)
        if n==66840:
            data.extend(h('4f40'))
        for i,page in enumerate(PAGES[n]):
            if i:
                wait()
                data.extend(h('4f40'))
            for j,text in enumerate(page):
                if j:
                    data.append(0x24)
                raw=h(f.batch.pack(text,14 if n in (66819,66873,66910,66949)else 8)['encoded'])
                marks.extend(pc()+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                data.extend(raw)
        data.extend(PADS.get(n,0)*SKIP)
        if n not in (66863,66949):
            wait()
        pos=0x3b0000+hi
    data.extend(base[pos:0x3b77b2])
    limit=pc()
    data.append(0)
    check(pc()<=STOP,'Overflow')
    bits=bytearray((len(data)+7)//8)
    for point in marks:
        bits[(point-FIRST)//8]|=1<<(point%8)
    edits=[(slot,f.event_direct.SLOT.pack(FIRST&65535,0x4f,limit&65535)),(FIRST,bytes(data)),
           (p.TABLE+(FIRST-p.FIRST)//8,bytes(bits))]
    info=dict(marks=marks,events={0x554:(FIRST,limit)},pauses=pauses,starts=starts,edits=edits,pages=PAGES)
    p.validate_layer(base,info)
    return info


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


def layer(base):
    from . import foxglove_help as help
    parts={0x554:event(base),**{n:help.event(base,n)for n in help.FIRST}}
    result=dict(edits=[item for part in parts.values()for item in part['edits']],
                marks=[m for part in parts.values()for m in part['marks']],
                events={n:part['events'][n]for n,part in parts.items()},parts=parts)
    p.validate_layer(base,result)
    return result


def combined(base):
    return p.q.yew.join(base,base,layer(base)['edits'])
