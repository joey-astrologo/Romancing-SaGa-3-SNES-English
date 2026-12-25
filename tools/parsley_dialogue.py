"""The Loanne companion question and Mikhail's duty at the city gate."""
from contextlib import closing
import json
import re
import sqlite3
from . import parsley as parent, loanne_party as party, sfc, yew
from .remaster import check

r,a=parent.r,party.a
ROOT=r.WORK/'parsley-dialogue'
TABLE=0x410000
CHARGE=('I cannot just abandon','my charge in Loanne.')
SPACE={0x494:(0x536430,0x536548,'bc815d84112c4d3ee9b891fafbb993ebcb59d8d9f678188d4a6254a347e32958'),
       0x43d:(0x536d20,0x536e00,'45d72b6b1c97da0a0b42aef1258e26430a2b510723bdbab8db0e6d6b363742b0')}
ORIGINAL={0x494:(0x3b33d3,0x3b3460,'47f775580133d98b34272790cdbf9a014fc73b0f7331f1dc6a3bcf3adf65245d'),
          0x43d:(0x3b1c3b,0x3b1c72,'653d4b6bc48bfa6b92deab189fc80bd9bf88e9d18abc0ae3686666d934993f96')}


def source():
    _,en=party.gate.source()
    check(en[50728]==[party.SPEECH[0],'*newline',party.SPEECH[1],'*pause','']and
          en[50735]==[party.CHOICES[0],'*newline']and en[50737]==[party.CHOICES[1]],'Wrong companion text')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        j,e=db.execute("select ja_cells,en_cells from messages where line=52210 and label='__0643'").fetchone()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    data=b''.join(sfc.control(c)or rev[c] for c in sfc.symbols(json.loads(j)))
    rom=r.rom_bytes()
    check(json.loads(e)==[' '.join(CHARGE),'','','','']and rom[0x3b1c5b:0x3b1c72]==data and
          list(sfc.occurrences(data,sfc.search_space(rom)))==[0x3b1c5b],'Changed Loanne duty')
    return {50728:party.SPEECH,50735:party.CHOICES[:1],50737:party.CHOICES[1:],52210:CHARGE}


def marker(pc):
    return 0x540000+(pc-0x530000)//8


def guard(b):
    rom=r.rom_bytes()
    ranges=[]
    for event,(lo,hi,digest)in SPACE.items():
        start,stop,sha=ORIGINAL[event]
        check(tuple(sfc.event_ranges(rom))[event][2:]==(start,stop)and
              b[start:stop]==rom[start:stop] and r.sha(b[start:stop])==sha,'Different gate event')
        check(b[lo:hi]==b[lo-0x400000:hi-0x400000]==rom[lo-0x400000:hi-0x400000]and
              r.sha(b[lo:hi])==digest and not any(b[marker(lo):marker(hi)]),'Occupied gate space')
        slot=TABLE+5*event
        check(b[slot:slot+5]==bytes(5),'Occupied gate slot')
        ranges.extend(((lo,hi),(marker(lo),marker(hi))))
    for n in range(3072):
        start,bank,end=a.event_direct.SLOT.unpack_from(b,TABLE+5*n)
        full=bank<<16
        check(not any(full+start<hi and full+end>=lo for lo,hi in ranges),'Event overlap')
    for hit in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x54]))',b,re.S):
        dest=int.from_bytes(hit[1],'little')
        check(not any(lo<=dest<hi for lo,hi in ranges),'Unexpected long reference')
    for n,start,end in ((0x496,0x63c0,0x6426),(0x4cd,0x6550,0x65f2),(0xb6d,0x6ca3,0x6d1c)):
        check(a.event_direct.SLOT.unpack_from(b,TABLE+5*n)==(start,0x53,end),'Wrong gate neighbour')
    check(b[0x3b3460:0x3b34a9]==rom[0x3b3460:0x3b34a9] and
          b[party.SLOT+5:party.SLOT+10]==bytes(5),'Unexpected 495 removal')


def event(base,events=tuple(SPACE)):
    guard(base)
    source()
    check(events and len(set(events))==len(events)and set(events)<=SPACE.keys(),'Wrong gate selection')
    edits,marks,limits,stops=[],[],{},{}
    for ev in events:
        origin,ceiling,_=SPACE[ev]
        first,last,_=ORIGINAL[ev]
        script=bytearray(base[first:0x3b340b if ev==0x494 else 0x3b1c5b])
        def pc():
            return origin+len(script)
        def emit(line,n):
            check((a.batch.width(line)+15)//16==n,'Changed gate line width')
            for block in a.cartridge.encode_blocks(line,n,a.batch.FONT,limit=14):
                marks.append(pc())
                script.extend(block)
        def delay(n):
            script.extend(bytes.fromhex('4e0150')*n)
        if ev==0x494:
            # The two initial lines occupy nine cells each and wrap automatically.
            emit(party.SPEECH[0],9)
            emit(party.SPEECH[1],8)
            delay(9)
            stops['talk']=pc()
            script.extend(base[0x3b3427:0x3b342b])
            emit(party.CHOICES[0],9)
            script.append(0x26)
            emit(party.CHOICES[1],7)
            delay(2)
            stops['menu']=pc()
            script.extend(base[0x3b3440:last])
        else:
            emit(CHARGE[0],8)
            script.append(0x24)
            emit(CHARGE[1],7)
            delay(6)
            stops['duty']=pc()
        check(pc()<ceiling,'Gate script overflow')
        limits[ev]=(origin,pc())
        edits.extend(((origin,bytes(script)+b'\0'),
                      (TABLE+5*ev,a.event_direct.SLOT.pack(origin&65535,0x53,pc()&65535))))
        bitmap=bytearray(marker(ceiling)-marker(origin))
        for pos in marks:
            if origin<=pos<ceiling:
                bitmap[marker(pos)-marker(origin)]|=1<<(pos%8)
        edits.append((marker(origin),bytes(bitmap)))
    return dict(events=limits,marks=sorted(marks),edits=edits,stops=stops)


def apply(base,events=tuple(SPACE)):
    return yew.join(base,base,event(base,events)['edits'])


# The full directory replacements above are diagnostic. Real gate routes
# keep the Japanese dispatcher, and switch banks only at the speaker.
NATIVE_HOOKS={0x494:0x3b3407,0x43d:0x3b1c57}
SCRIPT={0x494:(0x536464,0x536547),0x43d:(0x536d20,0x536d7c)}
HANDLER=0x536d80
FALLBACK=0x53383b


def speakers(base):
    from . import name_entry
    info=event(base)
    check(base[FALLBACK:FALLBACK+4].hex()=='5c8c1cc0' and
          r.sha(base[0x532d00:0x532d41])=='dc6783548d0663d7f0d16eedd97f4351c276ac3d354599d4f5d6dd3cbcfd9546' and
          r.sha(base[0x533800:0x53383f])=='5778910fbadd3d0ab36ac319e03d923a70aed181fca34c5492c1e4f5ac5d4ce6',
          'Wrong 85B/85C fallback')
    code=name_entry.assemble('parsley_dialogue')
    check(HANDLER+len(code)<=SPACE[0x43d][1],'Speaker overflow')
    edits=[(FALLBACK,bytes.fromhex('5c806d53')),(HANDLER,code)]
    scripts=dict(info['edits'])
    marks=[]
    for ev,(origin,limit) in SCRIPT.items():
        pos=NATIVE_HOOKS[ev]
        old=SPACE[ev][0]
        shift=pos-ORIGINAL[ev][0]
        body=scripts[old][shift:]
        check(base[pos:pos+2]==body[:2]==b'\x4b\x00' and origin+len(body)-1==limit,
              'Changed gate speaker')
        edits.extend(((pos,bytes.fromhex('4f5c')),(origin,body)))
        bits=bytearray(marker(limit)+1-marker(origin))
        for pc in info['marks']:
            if old<=pc<info['events'][ev][1]:
                new=origin+(pc-old)-shift
                check(origin<=new<limit and 0x50<=body[new-origin]<=0x5f,'Invalid gate marker')
                marks.append(new)
                bits[marker(new)-marker(origin)]|=1<<(new%8)
        edits.append((marker(origin),bytes(bits)))
    check(len(set(marks))==len(marks)==48,'Unexpected speech extent')
    return dict(events=SCRIPT,marks=sorted(marks),edits=edits,stops={**info['stops'],'duty':SCRIPT[0x43d][1]})


def build(base):
    cart=yew.join(base,base,speakers(base)['edits'])
    expected=[(0x43d,0x3b1c57,1),(0x494,0x3b3407,1),(0x85b,0x3c3106,1),(0x85c,0x3c3238,1)]
    tag=bytes.fromhex('4f5c')
    check([(ev,cart.find(tag,lo,hi),cart.count(tag,lo,hi))for ev,_,lo,hi in sfc.event_ranges(r.rom_bytes())
           if tag in cart[lo:hi]]==expected,'Unexpected gate callers')
    return cart
