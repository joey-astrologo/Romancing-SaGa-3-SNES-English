"""Both paths through the dark room and the first syllable of Monika's name."""
from contextlib import closing
from functools import lru_cache
import json
import sqlite3
from . import larkspur_pool as p,larkspur_return as old
from .remaster import check

r,f,h=p.r,p.f,p.h
ROOT=r.WORK/'larkspur-dark'
REGIONS={0x4ab:(0x734068,0x734c40),0x4ac:(0x737f48,0x738bd0),0x4b0:(0x730960,0x730c28)}
PREVIOUS={
    0x4ab:(0x436d76,0x436ff1,'7d9122c77d7c2394696d1a43a071486f6634a9fba2eb800800e187ed059452c5'),
    0x4ac:(0x446a92,0x446d8b,'425b79abe5c3b8f0c1272a56ecdeefc79b7a160b45a5cccb7e318ea27d6c1e0d')}
NATIVE={
    0x4ab:(0x3b3a9b,0x3b3ce2,'90a276df9867485042845d58c9db9ce8cddc0a321145083dd536cb5d138bda02'),
    0x4ac:(0x3b3ce2,0x3b3f71,'09360e39cf20612f06152eb8050ccda28e44e368d34b78a7e67a705511ef3a78'),
    0x4b0:(0x3b40a5,0x3b40b0,'d1df8af63220bdf28a0a68815aa0c3bb2f63e0b083c94064b60700519672ce11'),
    0x4b1:(0x3b40b0,0x3b40b9,'9c3347bc8568b9f3885e17015d8fdf9a9ff319b2526288fb283db7ba394bbfb8')}
STARTS={47516:0x3aed,47527:0x3af9,47540:0x3b0a,47547:0x3b14,47559:0x3b2d,47564:0x3b34,
        47572:0x3b41,47577:0x3b51,47598:0x3b7a,47608:0x3b87,47615:0x3b97,47635:0x3bd0,
        47648:0x3bee,47667:0x3c1f,47678:0x3c35,47686:0x3c44,47692:0x3c49,47706:0x3c7c,
        47713:0x3c84,47719:0x3c8e,47724:0x3c94,47729:0x3c95,47736:0x3ca3,47741:0x3cb6,
        47746:0x3cc4,47758:0x3cd1,47784:0x3ce6,47800:0x3d21,47804:0x3d32,47815:0x3d63,
        47823:0x3d80,47826:0x3d90,47832:0x3d9a,47836:0x3da9,47844:0x3dc7,47850:0x3de5,
        47866:0x3e35,47883:0x3e71,47890:0x3e82,47900:0x3ea0,47909:0x3eb1,47917:0x3ecc,
        47943:0x3f2c,47946:0x3f31,47953:0x3f3c,47961:0x3f56}
# Vertical bar = line break. Slash = pause. The first speech in each pair
# can stay visible while the other speaker writes to the second window.
LAYOUT={
    47516:'Milady!|Lady #!',47527:'Over here!|@!/',47540:"Where?|I can't see!",
    47547:'Over here!|Follow my voice!/',47559:'Ahh!',47564:'Ouch!',47572:'Are you okay?',
    47577:"Yes, I'm fine./But I can't see|anything either./",
    47598:'@,|are you there?/',47608:"|Yes, I'm right here./",
    47615:"That's a relief.|I thought you'd vanished./Can you take my hand?|I don't like it here|in the dark./",
    47635:"You needn't worry./I'm sure someone will|come looking for us|right away./",
    47648:"I'm sorry, @./You're in this mess|because of me./",
    47667:'This was never your fault, Milady!/',
    47678:"There's no need for such|formalities. You can|call me #./",
    47686:'But.../',47692:"Since my father's passing,/only my brother calls me|by just my given name./But I wouldn't mind you|doing the same./",
    47706:'|',47713:'One more time.../',47719:'|#',47724:'|',47729:'Huh!?',
    47736:'Hey! Over here!|',47741:"It looks like help's|on the way.",
    47746:'Oh good!|Thank you, @',47758:'#...',
    47784:'Oh lovely Loanne,|you are a shining star!/Whoops. I did not mean|to ruin the mood./',
    47800:"You're safe!/",47804:'Yes.|And my voice is as vibrant|and filled with staccato as ever.|Do-Re-Mi-Fa.../',
    47815:"We'll be okay.|I'm sure help will come./",
    47823:'While I have you here—are the|two of you together?',47826:'What!?/',
    47832:"Where'd you ever|get that idea!?/",
    47836:"You just seem to|be...comfortably close.|That's all./",
    47844:"And how do you know|that when it's pitch|black?/",
    47850:"Acoustics. Like a bat, my voice|lets me see the size and shape|of the room./Your breathing tells me where|you are...as well as how you|must be feeling./",
    47866:"Well, you clearly don't know what|you're talking about. This is Lady|#, sister of|the marquis of Loanne./Nobles are not permitted to|fraternize with commoners|in that way./",
    47883:'Is that so?/',47890:'@?|Where are you?|Please take my hand./',47900:"Yes, Milady.|I'm right here./",
    47909:'Thank you.|I was a bit...unnerved./',
    47917:"I'm happy to be of service.|I'd never have thought I'd be so|blessed as to enjoy such skinship|with #./And @, I must|confess that your hand is not one|I much desire to feel pressed|against my own./Hahaha!/",
    47943:'What!?',47946:'Hey!',47953:'Yo!|Over here!',47961:'Fear not—help is on|the way!/',
    48121:'Uh...',48123:'#.',48128:'^...',48131:'#.'}
PREVIOUS_LINES=(47547,47564,47883,47909,47961)
LINES=tuple(n for n,t in LAYOUT.items()if n not in PREVIOUS_LINES and t.strip('|'))
WIDE={47667,47692,47804,47823,47850,47866,47917}


@lru_cache(maxsize=1)
def parent():
    cart=p.build(p.b.read())
    check(r.sha(cart)==p.SHA,'Changed reader')
    return cart


def source(base):
    for n,(first,end,digest)in NATIVE.items():
        check(r.sha(base[first:end])==digest,f'Changed native {n:X}')
        slot=f.event_direct.SLOT.unpack_from(base,f.slot(n))
        if n in PREVIOUS:
            a,z,sha=PREVIOUS[n]
            check(slot==(a&65535,a>>16,z&65535)and r.sha(base[a:z])==sha,'Changed dark pilot')
        else:
            check(slot==(0,0,0),'Changed syllable selector')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'握':h('231f'),'一':h('e5'),'調':h('2224')})
        result={}
        for n,text in LAYOUT.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone())
            parts=''.join(en).replace('*NPCname $00','@').replace('*NPCname $06','#').replace('*putNumber #00F3','^')
            def normalized(value):
                return [' '.join(page.split())for page in value.split('/')]
            check(normalized(parts.replace('*newline',' ').replace('*pause','/'))==normalized(text.replace('|',' ')),
                  f'Changed Steam {n}')
            if n not in STARTS:
                check([v for v in ja if v]=={48121:['モ‥'],48123:['*NPCname $06'],48128:['*putNumber #00F3','‥'],48131:['*NPCname $06']}[n],
                      f'Changed syllable {n}: {ja}')
                continue
            raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([v for v in ja if not v.startswith(';')]))
            if n in (47615,47746,47758):raw=raw[1:]
            if n==47648:raw=raw.replace(h('c5245a'),h('c55a'))
            if n==47686:raw=raw[:-1]
            if n==47850:raw=raw[:6]+raw[8:]
            if n==47866:raw=raw.replace(b'$',b'',3).replace(h('e72c86'),h('e786'))
            if n==47890:raw=raw.replace(h('e72420'),h('e720'))
            start=0x3b0000+STARTS[n]
            check(base[start:start+len(raw)]==raw,'Different Japanese '+str(n))
            result[n]=start,start+len(raw)
    return result


def event(base):
    check(r.sha(base)==p.SHA,'Wrong empty reader')
    bounds=source(base)
    events,edits,points,waits,marked,where={},{},[],{},{},{}
    def pc():
        return first+len(data)
    def put(blocks):
        for block in blocks:
            points.append(pc())
            data.extend(block)
    def start(n):
        where[n]=pc()
    def finish(n):
        events[n]=where[n],pc()
        edits[f.slot(n)]=f.event_direct.SLOT.pack(where[n]&65535,0x73,pc()&65535)
        data.append(0)
    def text(n,row):
        if not row:
            return
        limit=14 if n in WIDE else 7 if n in (47559,47564)else 9
        tag=next((t for t in old.TAGS if t in row),None)
        if tag:
            actor,default=old.TAGS[tag]
            custom=old.glyphs(row,limit,tag)
            fixed=old.glyphs(row.replace(tag,default),limit)
            if n==47758:
                # The fixed spelling ends sooner. Preserve the six cells
                # through the automatic transition on both leading roles.
                fixed.extend([h('4e0150')]*(len(custom)-len(fixed)))
            data.extend([0x33,0x30+actor,0xcc,0x4e,2,0x4e,2+sum(map(len,custom))])
            put(custom)
            data.extend([0x4e,sum(map(len,fixed))])
            for block in fixed:
                if block[0]==0x4e:data.extend(block)
                else:put([block])
        else:
            put(old.glyphs(row,limit))
    def jump():
        data.extend([0x4e,0])
        return len(data)-1
    def link(indices):
        for i in indices:
            check(0<len(data)-i-1<256 and data[i]==0,'Invalid short branch')
            data[i]=len(data)-i-1
    initials={}
    for n,(first,stop)in REGIONS.items():
        check((first,stop)in p.free(p.b.read()),'Invalid dark room range')
        data=bytearray()
        begin=len(points)
        start(n)
        if n==0x4b0:
            data.extend(h('3336cc04b1'))
            put(old.glyphs('Uh...',9))
            data.extend(h('2b2024'))
            put(old.glyphs('Monika.',9))
            finish(n)
            start(0x4b1)
            check(base[0x3b3a9b:0x3b3aed].count(h('410019f3'))==1,'Changed temporary pointer')
            # EF00 is F319 for the three-person comparison. Read the first
            # name byte while choosing this syllable, then restore EF00.
            data.extend(h('410000f3'))
            exits=[]
            pairs=[(0xa4,'M')]+[(0xe6+i,chr(65+i))for i in range(26)]
            for pos in range(0,len(pairs),9):
                links=[]
                for code,letter in pairs[pos:pos+9]:
                    data.extend([0x45,0,code])
                    links.append((jump(),letter,code))
                escape=jump()
                for hop,letter,code in links:
                    link([hop])
                    initials[code]=pc()
                    put(old.glyphs(letter+'...',9))
                    if hop!=links[-1][0]:exits.append(jump())
                link(exits)
                exits=[jump()]
                link([escape])
            # Preserve Japanese handling of a legacy or blank initial.
            fallback=pc()
            data.extend(h('410019f34f2a00f3e92b20244a06'))
            done=jump()
            link(exits)
            restore=pc()
            data.extend(h('410019f32b2024'))
            put(old.glyphs('#.',9,'#'))
            link([done])
            finish(0x4b1)
        else:
            lo,end,_=NATIVE[n]
            for k,(a,z)in bounds.items():
                if not lo<=a<end:
                    continue
                gap=base[lo:a]
                if k==47598:
                    choice=pc()+gap.index(h('45000304ac'))
                if k==47713:
                    # One previous blank line now holds the hesitation.
                    data.extend(h('4e0150'))
                if k==47736:
                    # Both speakers react simultaneously to the rescue.
                    check(gap==h('3c0a13a3ea2b201e5f3c000a23'),'Other exclamation')
                    data.extend(gap[:4])
                    text(47729,LAYOUT[47729])
                    gap=gap[5:]
                data.extend(gap)
                for j,page in enumerate(LAYOUT[k].rstrip('/').split('/')):
                    if j:
                        data.extend(h('4f40'))
                    at=len(points)
                    rows=page.split('|')
                    check(len(rows)<=(4 if k in WIDE else 3),'Tall speech')
                    for i,row in enumerate(rows):
                        if i and (k,i)!=(47678,1):
                            data.append(0x24)
                        text(k,row)
                    marked[k,j]=points[at:]
                    if k==47686:
                        # Opening the next overlapping window requires its own advance.
                        waits[k,j]=pc()+3
                    elif j<LAYOUT[k].count('/'):
                        waits[k,j]=pc()
                        data.append(0x2c)
                lo=z
            data.extend(base[lo:end])
            finish(n)
        check(pc()<=stop,f'Out of space {pc():06X}')
        edits[first]=bytes(data)
        for addr,mask in p.map_edits(base,first,pc()-1,points[begin:]):
            check(addr not in edits,'Overlapping marks')
            edits[addr]=mask
    return dict(events=events,edits=sorted(edits.items()),marks=points,waits=waits,lines=LINES,
                choice=choice,marked=marked,initials=initials,restore=restore,fallback=fallback)


def build(base):
    return p.c.q.yew.join(base,base,event(base)['edits'])


SHA='e674cacaf82056e24d378a6eedcd9b269d4969286802dfe39c4656e7448d7b48'
FINAL=ROOT/SHA[:8]
