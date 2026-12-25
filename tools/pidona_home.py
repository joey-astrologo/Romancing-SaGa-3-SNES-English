"""The doorman at Thomas's home. Pidona events 532 and 533."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import sorrel_audit as audit,name_entry
from .remaster import check

v,r=audit.v,audit.r
a=v.scene.a
h=bytes.fromhex
slot=v.scene.c.show.slot
PAGES={
    65659:(("Ahem... And who","might you be?"),("Oh, you're a friend of","Master Thomas,","you say?")),
    65686:(("I'm afraid","Master Thomas","is away at the moment."),),
    65700:(("Master Thomas","is in the room","to the far left."),)
}
LIMITS={0x532:0x534340,0x533:0x534400}
CODE=0x6b0460
MASK=0xb8bf


def guard(base):
    stock=r.rom_bytes()
    for lo,hi,pin in (
        (0x3b68d1,0x3b6947,'6d335eb6f06d2be9c106640d2b2600507e2c74405d11efdc4f5b2c3b86b911ab'),
        (0x679600,0x679693,'9461fa011fae75d46f7b25460a8d35198c7bd49e568163d5ef0364c1b2d7a004'),
        (0x5d19b0,0x5d1a70,'1c7e02a966b316b6d7794dadd4618bf9c610bc03be2719018fc55874f21cc74e'),
        (0x5d1a70,0x5d1aa2,'8215ad594eef865bb48404fda9bcac03a1ab88c2dd01c225583b178b63d98eb8'),
        (0x5d30c0,0x5d3100,'b4c422fa305f010bed3ff7fb330ef648138c6b1f4f208f1f73f4b587aa998211'),
        (0x53ca00,0x53ca80,'4769f5758402bf9a22b95af6ad73f6fd0b7e6ef592a42f031b06ca9367b1693f'),
        (0x6b0800,0x6b0860,'3c25347826e72fa65736d5dea258a14004043f18a1f5255d8b525400cf209bff'),
        (CODE,0x6b0700,'f97f06b905bc1d4e51ee49130ae8f54a24f3bb46ce85262af99f038bcf9e19ed')):
        check(r.sha(base[lo:hi])==pin,'Changed Pidona dependency '+hex(lo))
    check(base[0x3d1498:0x3d14a0]==h('95e5a08e50505050') and
          base[0x5d1aa0:0x5d1ba0]==a.name_window.default_masks('Master Thomas,',a.batch.FONT,6)[128:]
          and base[0x5d1cb0:0x5d1cf0]==a.name_window.default_masks('Master',a.batch.FONT,3)[128:]
          and base[0x5d5400:0x5d5403]==base[0x5d60c0:0x5d60c3]==h('ad20d5') and
          base[0x534740:0x534743]==h('c90f42') and base[slot(0x532):slot(0x534)]==bytes(10),
          'Different prefix or dispatch')
    spans=((0x534210,0x534341),(0x53435b,0x534401),(CODE,0x6b0700),(0x6b0800,0x6b0860))
    for lo,hi in spans:
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000],
              'Occupied Pidona area '+hex(lo))
    for n in range(3072):
        l,b,u=a.event_direct.SLOT.unpack_from(base,slot(n))
        check(b!=0x53 or u&MASK,'Unexpected shared filter '+hex(n))
        check(all((b<<16|u)<lo or (b<<16|l)>=hi for lo,hi in spans),'Shared event space')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x6b]))',base,re.S):
        check(all(not lo<=int.from_bytes(m[1],'little')<hi for lo,hi in spans),'Long reference to home')
    check(not any(base[0x540842:0x540881]),'Occupied home markers')


def source(base):
    ranges=audit.doorman(base)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for n,pages in PAGES.items():
            cells=json.loads(db.execute('select en_cells from messages where line=?',(n,)).fetchone()[0])
            raw=''.join({'*pause':'|','*newline':' ','*NPCname $03':'Thomas'}.get(x,x)
                        for x in cells if not x.startswith(';'))
            check([' '.join(x.split())for x in raw.split('|')]==[' '.join(p) for p in pages]+[''],
                  'Different Steam line '+str(n))
    return ranges


def event(base):
    guard(base)
    ranges=source(base)
    marks,pauses,names,edits,events=[],[],[],[],{}
    def emit(text,count=None):
        width=a.batch.width(text)
        blocks=(width+15)//16
        check(blocks<=9,'Long line '+text)
        for blob in list(a.cartridge.encode_blocks(text,blocks,a.batch.FONT,limit=14))[:count]:
            local.append(len(script))
            script.extend(blob)
        return blocks
    def npc():
        script.extend(h('4a03'))
        actors.append(len(script))
    def master():
        emit('Master',2)
        # Keep four stock tiles. The live keyboard supplies its own length
        # and uses a second call for very short spellings to fit the prefix.
        script.extend(h('4f5c030408'))
        npc()
        script.extend(h('4e08'))
        npc()
        script.extend(h('4e04'))
        npc()
        npc()
    for key,lo,hi,lines in [(0x532,0x3b68d1,0x3b6924,(65659,65686)),(0x533,0x3b6924,0x3b6947,(65700,))]:
        script=bytearray()
        local,waits,actors=[],[],[]
        for line in lines:
            start,end=ranges[line]
            script.extend(base[lo:start])
            lo=end
            for page in PAGES[line]:
                if waits or key==0x533:
                    script.extend(h('4f40'))
                full=False
                for i,text in enumerate(page):
                    if i and not full:
                        script.append(0x24)
                    if 'Thomas' in text:
                        check(text in ('Master Thomas','Master Thomas,') and
                              a.batch.width(text.replace('Thomas','WWWWWWWW'))<128,'Wide name')
                        master()
                        full=False
                    else:
                        full=emit(text)==9
                waits.append(len(script))
                script.append(0x2c)
        script.extend(base[lo:hi])
        limit=LIMITS[key]
        start=limit-len(script)
        check(start>=(0x534210 if key==0x532 else 0x53435b),'Home text overflow '+hex(start))
        origin=start
        if key==0x532:
            check(start==0x53424a and script[:19]==base[0x3b68d1:0x3b68e4]
                  and script[17:19]==h('4b01'),'Wrong native speaker')
            # Thomas's short route never reaches this speaker. Keeping
            # the initial gate in FB preserves its original selector cost.
            origin+=17
            edits.extend([(0x3b68e2,h('4f5c')),(0x53ca3f,h('5c00086b'))])
        else:
            edits.append((slot(key),a.event_direct.SLOT.pack(start&65535,0x53,limit&65535)))
        events[key]=(origin,limit)
        edits.append((origin,bytes(script[origin-start:])+bytes(1)))
        marks.extend(start+n for n in local)
        pauses.extend(start+n for n in waits)
        names.extend(start+n for n in actors)
    bits=bytearray(0x3f)
    for pc in marks:
        index,b=divmod(pc-0x534210,8)
        bits[index]|=1<<b
    code=name_entry.assemble('pidona_home')
    check(CODE+len(code)<=0x6b0860 and not any(code[0x160:0x3a0]) and len(names)==12 and len(pauses)==4,'Home reader overflow')
    # BIT #imm16 + untaken BEQ takes the five slow cycles of the original
    # LDA abs16. A already holds the same limit in both normal miss paths.
    test=h('89bfb8f004')
    edits.extend([(0x540842,bytes(bits)),(CODE,code[:0x160]),(0x6b0800,code[0x3a0:]),(0x6b05c0,struct.pack('<12H',*(x&65535 for x in names))),
                  (0x6b0600,a.name_window.default_masks('Master Thomas',a.batch.FONT,6)[128:]),
                  (0x5d1a22,test+h('5c03545d5c60046b')),
                  # Take only the B8E5 limit miss. Other Pidona and
                  # Sinon returns still enter through the original load.
                  (0x5d30c8,h('28')),(0x5d30f1,test+h('5cc3605d5c00056b')),
                  # Preserve the taken branch on every old miss. The two
                  # previous hits jump past both instructions.
                  (0x67967f,h('89bfb8d0ac5c40056b')),(0x679630,h('5c404753'))])
    return dict(events=events,marks=marks,waits=pauses,names=names,edits=edits)


def build(base):
    cart=v.scene.yew.join(base,base,event(base)['edits'])
    check(cart[0x5d1a70:0x5d1d40]==base[0x5d1a70:0x5d1d40],'Overwrote the earlier Master prefix')
    return cart
