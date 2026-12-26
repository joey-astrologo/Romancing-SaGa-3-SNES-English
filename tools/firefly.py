"""Thomas's first audience with Muse, from the front door to the interruption."""
import json
import sqlite3
from contextlib import closing
from . import cosmos as c, cartridge
from .remaster import check

r,n,h=c.r,c.n,c.h
f=n.a.f
ROOT=r.WORK/'firefly'
FIRST,STOP=0x753c80,0x755258
# Exclusive ends in the unmodified Japanese script, retaining scene changes between speeches.
SPEECH={
    66238:(0x707b,0x7086,8),66248:(0x7091,0x70b4,14),66266:(0x70b7,0x70be,8),
    66272:(0x70c7,0x70d6,8),66282:(0x70e4,0x70f3,8),66291:(0x70fe,0x7188,14),
    66316:(0x718f,0x71ab,8),66342:(0x71e5,0x7218,14),66350:(0x721a,0x723c,8),
    66362:(0x723f,0x726e,14),66374:(0x7273,0x72c6,14),66388:(0x72c7,0x732b,14),
    66410:(0x7333,0x7362,14),66421:(0x7368,0x7380,8),66431:(0x7386,0x7392,14),
    66437:(0x739b,0x73cf,14),66448:(0x73d1,0x73e2,8),66458:(0x73e9,0x7401,8),
    66465:(0x7404,0x7445,14),66483:(0x7453,0x745b,8),66490:(0x7467,0x7473,8)}
INTRO='Allow me to introduce myself. My name is @. My grandfather...'
WIDTHNAME='WWWWWWWW'


def width(text):
    return f.batch.width(text.replace('@',WIDTHNAME))


def wrap(text,slots):
    lines=[]
    for token in text.split():
        if not lines or width(lines[-1]+' '+token)>16*min(slots,13):
            lines.append(token)
        else:
            lines[-1]+=' '+token
    check(all(width(row)<=16*slots for row in lines),'Long word')
    return tuple(lines)


def source(base):
    check(r.sha(base[0x3b7057:0x3b7477])=='42e4ef291621b169fed8be456e6e82b2cb1e224b07cba00b7eb16c42a590f0c4',
          'Changed original script')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=list(db.execute('select line,ja_cells,en_cells from messages where line between 66238 and 66490 order by line'))
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    rev.update({'へ':h('9e'),'一':h('e5'),'*member $00':h('3900'),'混':h('2225'),'べ':h('dd'),'然':h('2298')})
    automatic=[]
    for line,stop in zip(SPEECH,[*list(SPEECH)[1:],66505]):
        lo,end,_=SPEECH[line]
        raw=base[0x3b0000+lo:0x3b0000+end]
        for k,j,_ in rows:
            if not line<=k<stop:
                continue
            for glyph in f.sfc.symbols(json.loads(j)):
                if raw.startswith((h('2b10'),h('2b18'),h('4f0c'))):
                    raw=raw[2:]
                encoded=f.sfc.control(glyph)or rev[glyph]
                if glyph=='*newline'and not raw.startswith(encoded):
                    automatic.append(k)
                else:
                    check(raw.startswith(encoded),'Wrong Japanese text in '+str(k))
                    raw=raw[len(encoded):]
        check(not raw,'Unmatched scene commands in '+str(line))
    check(automatic==[66291,66342,66350,66388,66410],'Different native line wraps')
    texts={i:''.join(json.loads(e)).replace('*newline',' ').replace('*member $00','@') for i,_,e in rows}
    check(set(texts)==set(SPEECH)|{66240,66254,66256,66259,66261,66462}and
          texts[66240]==texts[66462]=='*pause'and texts[66248]==INTRO and
          all(texts[i].strip()=='...'for i in (66254,66256,66259)),'Unexpected story beats')
    pages={}
    for line,(_,_,slots)in SPEECH.items():
        pages[line]=[wrap(t,slots)for t in texts[line].split('*pause')if t.strip()]
    pages[66248]=[('Allow me to introduce myself.','My name is @.','My grandfather... ... ... ...'),
                  wrap(texts[66261].removesuffix('*pause'),14)]
    check(texts[66458]=='You see, in Loanne... ...and here I am today.','Changed transition')
    pages[66248][1]=("...and that's more or less", "how I came to be here.")
    pages[66272]=[('Lady Muse,','you have a guest.')]
    pages[66291][0]=("...And the evil wizard's curse was","finally lifted, turning the frog",
                     "back into a princess. And what","happened to the wizard?")
    pages[66291][2]=("He was turned into a frog","and then a gnome!")
    pages[66316]=[('The end.','Now go outside','and play!')]
    pages[66342]=[('Forgive my appearance.',"I fear I'm mostly bedridden these days.")]
    pages[66350][1]=('My name is @.',)
    pages[66362]=[("My name is Muse. The pleasure",
                   "is all mine. Thank you very much","for coming all this way to see me.")]
    pages[66374][0]=("If I had only known that","Clemens's daughter was living","under such conditions...")
    pages[66374][2]=("You're more than welcome to come","live with my grandfather in Loanne.",
                     "I'm sure he would be thrilled to have you.")
    pages[66388][0]=("I would be truly honored, but in","my current condition I'm afraid",
                     "I am unable to undertake the","long journey to Loanne.")
    pages[66410]=[("But that shouldn't keep you from","going, Charl. I'm sure you'd rather",
                   "get far away from Ludwig.")]
    pages[66421]=[('I will not leave','your side, Milady.')]
    pages[66437][1]=('My life is limited to my bed,','so I would love to hear stories','of the outside world.')
    pages[66448][0]=('As a matter of fact, I','do have a story for you.')
    pages[66465][1]=('Something about the Count','intrigues me... If I were to get',
                     'bitten by a vampire, maybe then','my body would...')
    pages[66490]=[("Haha! I'm only","joking, Charl.")]
    pages[66448].append(('You see, in Loanne...',))
    pages[66458]=[('...and here I am today.',)]
    pages[66437][0]=('@, do you have','any fun adventure stories to share?')
    for line,seq in pages.items():
        if line in (66248,66448,66458):
            continue
        check([' '.join(rows)for rows in seq]==[' '.join(t.split())for t in texts[line].split('*pause')if t.strip()],
              'Changed Steam prose '+str(line))
    words=' '.join(' '.join(texts.values()).replace('*pause',' ').split())
    lines=' '.join(text for seq in pages.values()for page in seq for text in page)
    check(words==lines,'Changed dialogue across page or scene boundaries')
    return pages


def event(base):
    check(r.sha(base)==n.SHA,'Wrong pilot')
    data=bytearray()
    marks,pauses=[],[]
    pages=source(base)
    pos=0x7057
    def pc():
        return FIRST+len(data)
    for line,(lo,end,slots)in SPEECH.items():
        data.extend(base[0x3b0000+pos:0x3b0000+lo])
        for i,page in enumerate(pages[line]):
            if i or line==66410:
                data.extend(h('4f40'))
            for j,text in enumerate(page):
                if j:
                    data.append(0x24)
                count=(width(text)+15)//16
                check(count<=slots or text=='My name is @.','Overflow '+text)
                if line==66248 and i==0 and j==2:
                    # The four timed ellipses must finish before each 2B 10 wait.
                    blocks=list(cartridge.encode_blocks('My grandfather...',6,f.batch.FONT))
                    dot=next(cartridge.encode_blocks(' ...',1,f.batch.FONT))
                    blocks.extend([bytes([0x53])+dot[1:]]*3)
                    check(len(blocks)==count,'Changed ellipses')
                elif '@'in text:
                    template=bytes(255 if ch=='@'else 128+f.batch.CODES[ch]for ch in text)
                    blocks=[bytes([0x50+k,0xff])+template for k in range(count)]
                else:
                    blocks=list(cartridge.encode_blocks(text,count,f.batch.FONT,limit=slots))
                for k,part in enumerate(blocks):
                    marks.append(pc())
                    data.extend(part)
                    if line==66248 and i==0 and j==2 and k>=count-4:
                        data.extend(h('2b10'))
            if line==66238:
                data.extend(h('2b18'))
            if line==66458:
                data.extend(h('4f0c'))
            pauses.append((line,i,pc()))
            data.append(0x2c)
        pos=end
    data.extend(base[0x3b0000+pos:0x3b7477])
    limit=pc()
    data.append(0)
    check(limit<STOP,'Long script')
    slot=f.slot(0x54e)
    check(base[slot:slot+5]==h('cb6543b26a'),'Different pilot')
    edits=c.edits(base,marks)+[(FIRST,bytes(data)),(slot,f.event_direct.SLOT.pack(FIRST&65535,0x75,limit&65535))]
    return dict(marks=marks,events={0x54e:(FIRST,limit)},pages=pages,pauses=pauses,edits=edits)


def build():
    b=n.read()
    return c.q.yew.join(b,b,event(b)['edits'])
