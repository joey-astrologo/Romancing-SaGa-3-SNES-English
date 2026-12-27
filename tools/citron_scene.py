"""The Kyrdlund introduction, hunters' trial greeting and party statistics."""
from .story_images import FIG as base
from . import checkpoint,field_blocks,places,town_choices as town,batch,residents
from .remaster import check

r=checkpoint.r
h=bytes.fromhex
ROOT=r.WORK/'citron'
CASES={'village':(1,0,0),'saved':(1,6,0),**{k:(1,6 if j==6 else 0,j) for j,k in enumerate(
           ('ferry','danger','heroism','chief','offer','nina'),1)},'resolved':(1,15,3),'trial':(0xae,0,0),
       'leader':(0xaf1,0,0),'wide':(0xaf1,0,0),'levels':(0xae6,5,24),'alias':(0xae8,4,34),
       'robin':(0xaea,3,14),'sparse':(0xaec,2,30),'minstrel':(0xaee,1,17),'maximum':(0xaee,1,41),
       'boy':(0xaf0,5,9),'sarah':(0xaf0,5,2),'credits':(0xaf1,0,0),'both':(0xaf0,5,9)}


def folder(cart,key):
    return ROOT/'maps'/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,flag,seed=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK='0',
               RS_TOWN_FLAGS=f'86={flag:x} ad=0',RS_TOWN_PARTY='1',RS_TOWN_LIMIT='3400')
    if i<0x100:
        extra.update(RS_TOWN_VILLAGE=str(seed))
    else:
        from .chicory_assist import encoded
        extra.update(RS_TOWN_FINALE=key,RS_TOWN_LAST='2b',RS_TOWN_NEXT='ff',RS_TOWN_PARTY='6',
                     RS_TOWN_NAME=encoded(0,'WWWWWWWW' if key=='wide' else 'stock').hex(),
                     RS_TOWN_MEMBER=str(flag),RS_TOWN_ID=str(seed),RS_TOWN_FLAGS='32=0 ad=0')
    if key=='credits':
        extra.update(RS_TOWN_LAST='17',RS_TOWN_NEXT='1b',RS_TOWN_LIMIT='5200')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


MEMBERS={0xae6:5,0xae8:4,0xaea:3,0xaec:2,0xaee:1}
PANELS=(*MEMBERS,0xaf0,0xaf1)
STATS=tuple(range(0xb1e,0xb2c))
LINES={1:(42317,),0xae:(69993,),**{i:(34223 if j==0 else 34259+8*j,)for j,i in enumerate(STATS)}}
# The name-only caller changes are excluded from the story counts.
LABELS=('HP','WP','MP','Sword/Greatsword','Axe/Club Lvl','Spear/Shortsword','Bow Lvl',
        'Martial Arts Lvl','Soryu Arts Lvl','Shucho Arts Lvl','Byakko Arts Lvl',
        'Genbu Arts Lvl','Solar Arts Lvl','Lunar Arts Lvl')


def actors(cart,*,triggers=None):
    """Walk map headers and the cumulative actor fields at C0:3E0E."""
    import struct
    maps=sorted(set(struct.unpack_from('<896H',cart,0x380500)))+[65536]
    check(len(maps)==663 and maps[0]==0xc00,'Map count')
    for start,end in zip(maps,maps[1:]):
        a=0x380000+start
        flags=cart[a]
        j=a+11+3*bool(flags&64)+5*bool(flags&32)
        place=cart[j+3]
        first,second=cart[j+5:j+7]
        p=j+7+2*(first&1)
        if first&2:
            p+=1+4*cart[p]
        if second&128:
            ident=0
            while p<0x380000+end and cart[p]<128:
                mask=cart[p]
                p+=1+2*bool(mask&32)+3*bool(mask&16)+bool(mask&8)
                if mask&4:
                    ident=struct.unpack_from('<H',cart,p)[0]
                    p+=2
                if mask&2:
                    p+=2
                yield ident,place,start
            check(p<0x380000+end and cart[p]==255,'Actor list end')
            p+=1
        if triggers is not None and second&64:
            # C0:3E85. Zones of type 8 carry a little-endian field command.
            count=cart[p]
            p+=3
            for _ in range(count):
                if cart[p]&12==8:
                    triggers.append((start,p+4,struct.unpack_from('<H',cart,p+4)[0]))
                    p+=6
                else:
                    p+=5
            check(p<=0x380000+end,'Zone list overrun')


def speakers(cart):
    from collections import Counter
    seen=Counter((i,place) for i,place,_ in actors(cart) if i in (1,0xae))
    check(seen=={(1,19):3,(0xae,60):20},'New speaker location')
    return seen


def original(cart):
    from contextlib import closing
    import sqlite3
    entries,forms=town.archive()
    data={}
    for i in (*LINES,*PANELS):
        e=entries[i]
        blob=town.event_rebuild.encode(e,forms)
        check(cart[e['start']:e['start']+len(blob)]==blob,'Native script '+hex(i))
        data[i]=blob
    speakers(cart)
    check(not any(op in (-1,-2)and args[0] in (1,0xae) for e in entries for op,args,_ in e.get('ops',[])),
          'New shared introduction')
    check(data[1]==h('4d3386664e054f16064e034f16075a5a6a4f11e7') and
          data[0xae]==h('4d5276815c7e526e5ee7'),'Welcome scripts')
    check(r.sha(b''.join(data[i]for i in PANELS))=='62ea2354e166c8312fdf779f02f1184b952ce4cf4b30d093902cf463381972b2',
          'Member controls')
    check(r.sha(b''.join(data[i]for i in STATS))=='b836edebbe5346f42251b82ed24498542558d27a6ec699a7c5032e73505cdfcf',
          'Status controls')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        def message(i):
            return db.execute('select ja,en from messages where line=?',LINES[i]).fetchone()
        check(message(1)==('ここは[*mapName]。','This is [*mapName].') and
              message(0xae)==('いらっしゃいませ。','Welcome, challengers.'),'Welcome sources')
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update({0x230c:'Ｐ'})
        from .field_voices import decode
        for j,i in enumerate(STATS):
            ja,en=message(i)
            token='[*'+('short' if j else 'long')+'EndingStatus #EF00]'
            text=''.join(glyphs[op.code] for op in decode(entries[i]['ops'],forms) if op.glyph)
            check(residents.japanese(ja)==residents.japanese(text+token),'Stat source '+hex(i))
            label='SP' if j==1 else LABELS[j]+(' Lvl' if j in (3,5)else '')
            check(en==label+' '+token+'\n','Status label')
    return data


def variable(s,count,template):
    for j in range(count):
        s.marks.append(len(s.data))
        s.raw(bytes([0x50+j,255])+template)


def compile_scripts(cart):
    from . import rosemary_pub_party
    data=original(cart)
    scripts={i:field_blocks.Script()for i in data}
    # The random transfers inherit the initial window. 003–007 need the
    # wide preset even though the greeting itself fits a small balloon.
    scripts[1].raw(h('4f1d')+data[1][1:14])
    scripts[1].row('This is '+places.names(cart)[19]+'.',14)
    scripts[0xae].raw(h('4d'))
    scripts[0xae].row('Welcome, challengers.',9)
    names=tuple(t for _,_,t in rosemary_pub_party.source())
    count=(max(map(batch.width,names))+15)//16
    for i in PANELS:
        s=scripts[i]
        pos=0
        for token in ({0xaf0:('4a09','4a02'),0xaf1:('3900',)}.get(i) or ('39%02x'%MEMBERS[i],)):
            a=data[i].index(h(token+'240b1e'),pos)
            # Move right-side panels one tile in so the rightmost digit
            # retains a screen margin after the longer weapon labels.
            s.raw(data[i][pos:a].replace(h('3c100128'),h('3c0f0128')))
            if i in MEMBERS:
                variable(s,count,h('fd'))
            elif i==0xaf1:
                s.row('@',15)
            else:
                s.row(names[int(token[-2:],16)],15)
            pos=a+2
        s.raw(data[i][pos:])
    for j,i in enumerate(STATS):
        s=scripts[i]
        start=21 if not j else 9
        pos=data[i].index(h('3def0024' if j else '3eef0024'),start)
        s.raw(data[i][:start])
        variable(s,8,bytes([128+batch.CODES[c]for c in LABELS[j]])+h('fd'))
        s.raw(data[i][pos+3:])
    return scripts,names


def changes(cart):
    import re,struct
    from . import name_entry,event_direct
    check(r.sha(cart)==base.SHA,'Expected Fig')
    scripts,names=compile_scripts(cart)
    fields=field_blocks.edits(cart,scripts,bank='62')
    slots={a:b for a,_,b in fields}
    table=bytearray()
    for j,i in enumerate((*STATS,*MEMBERS)):
        start,bank,end=event_direct.SLOT.unpack(slots[0x410000+5*i])
        s=scripts[i]
        off=128*MEMBERS[i] if i in MEMBERS else 119-batch.width(LABELS[j])
        size=3 if i in MEMBERS else 3+len(LABELS[j])
        check(bank==0x62 and off>=0 and start+s.marks[-1]+size<end,'Status bounds')
        table.extend(struct.pack('<HHHH',end,start+s.marks[0]+size,start+s.marks[-1]+size,off))
    labels=bytearray(84)
    for j,name in enumerate(names):
        struct.pack_into('<H',labels,2*j,0xd700+len(labels)-8)
        labels.extend(batch.CODES[c] for c in name)
        labels.append(255)
    code=name_entry.assemble('last_status')
    check(len(code)==266 and len(table)==152 and len(labels)<0x300,'Status storage size')
    data={0x49d400:code,0x49d600:table,0x49d700:labels}
    stock=r.rom_bytes()
    for a,d in data.items():
        check(cart[a:a+len(d)]==stock[a-0x400000:a-0x400000+len(d)],'Status storage in use')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x49))',cart,re.S):
        addr=int.from_bytes(m[1],'little')
        check(all(not a-8<=addr<a+len(d)+8 for a,d in data.items()),'Status reference')
    check(0x49 not in cart[0x410002:0x413c00:5],'Bank 49 scripts')
    check(cart[0x49952a:0x499531]==h('a97d005ca2a267') and cart[0x75f648:0x75f64f]==h('c00c00f002c678'),
          'Status hook')
    data[0x49952a]=h('5c00d449')
    return fields+[(a,cart[a:a+len(d)],bytes(d))for a,d in data.items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def first_card(cart):
    from . import teak_trade
    path=folder(cart,'staff')
    if not (path/'sha256.txt').exists():
        teak_trade.capture(path,cart,script='staff_roll.lua',extra=dict(RS_FIRST_CARD='1'))
