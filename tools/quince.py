"""Additional field storage in the expanded 4D mirror, with a separate bank 51 glyph map."""
from . import primrose as p, yew
from .remaster import check
import re

r=p.r
ROOT=r.WORK/'quince'
h=bytes.fromhex
FIRST=0x4d5800
STOP=0x4e0000
TABLE=0x51a120
SIZE=(STOP-FIRST)//8
PARENT=p.SHA
HOOK=0x542000
READER=HOOK+0xa0


def references(image):
    for item in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x4d\x51\x54]))',image,re.S):
        yield int.from_bytes(item[1],'little')


def free(base):
    """Return aligned unmodified runs around all long operands, with an eight-byte margin."""
    stock=r.rom_bytes()
    check(base[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'4D was modified')
    avail=bytearray([1])*(STOP-FIRST)
    for image in (stock,base):
        for pc in references(image):
            check(not(TABLE<=pc<TABLE+SIZE or HOOK<pc<HOOK+0x88 or READER<=pc<READER+0x38),
                  'Reserved Quince address '+hex(pc))
            lo=max(0,pc-FIRST-8)
            hi=min(len(avail),pc-FIRST+9)
            if lo<hi:
                avail[lo:hi]=bytes(hi-lo)
    for n in range(3072):
        lo,bank,hi=p.w.w.f.event_direct.SLOT.unpack_from(base,0x410000+n*5)
        check(bank!=0x4d and (bank!=0x51 or hi<TABLE&65535 or lo>=TABLE%65536+SIZE),
              'Active script occupies Quince region')
    return tuple((FIRST+((m.start()+7)&~7),FIRST+(m.end()&~7))for m in re.finditer(b'\x01{80,}',avail))


def reader(base):
    check(r.sha(base)==PARENT,'Expected Primrose')
    check(r.sha(base[HOOK:HOOK+256])=='eee1689301357e483f58aa9ccf322e9ee8f33c030bf57b29b84eda906704fcef'
          and r.sha(base[TABLE:TABLE+SIZE])=='ec61c6d3c1dd79ab7399c95a6906a057be5c70606c74bf148ca82b220a12e991'
          and base[TABLE:TABLE+SIZE]==base[TABLE-0x400000:TABLE-0x400000+SIZE],
          'Occupied glyph map or reader')
    # The low-bank comparison replaces the old EF comparison. On the EF
    # path the extra CMP/BNE takes exactly the time of the removed long
    # jump. Copy the original comparison, bit test and exits locally.
    check(base[0x415849:0x415866]==h('c91000 b0ed a578 38 e90188 c90006 b0e2 da 4a4a4a aa e220 bf405be1 80b9'),
          'Changed event 5F4 reader')
    entry=h('c956904b c9efd043 c220a58d')
    ef=bytearray(base[0x415849:0x415866])
    ef[4],ef[15],ef[-1]=0x45-0x11,0x45-0x1c,0
    prefix=entry+ef+base[0x41581f:0x415841]+h('c9efd0f8')
    # Relocate the 53/55 comparisons unchanged except the two targets
    # for the new bank and the high-half jump. Preserve 54:2092 +/-8.
    body=bytearray(base[HOOK+12:HOOK+0x45])
    body[7],body[0x21-12]=0xcc-0x57,0xd4-0x65
    check(len(prefix)==0x4f and len(prefix+body)==0x88,'Moved entry point')
    extra=h('c94d d0b4 4ca020 ea 5c00105d')
    # X is restored and the bit is tested in the existing reader at 41:581F.
    code=h('c220 a58d c91000 b018 a578 3a 38 e90058 900f da 4a4a4a aa e220 bf20a151 5c1f5841 e220 5c105bfa')
    return [(HOOK,prefix+body),(HOOK+0xcc,extra),(READER,code)]


def legacy(base):
    """Reproduce the first trial for isolated dialogue checks only."""
    code=dict(reader(base))[READER]
    return yew.join(base,base,[(HOOK,h('c956 9008 c9ef d04d 803b eaea')),(HOOK+0x13,h('39')),
                               (HOOK+0x45,h('c220 a58d 5c495841 c94d d0f0 4ca020 ea c9ef d0e8')),
                               (READER,code),(TABLE,bytes(SIZE))])


def edits(base,marks=()):
    spans=free(base)
    bits=bytearray(SIZE)
    for pc in marks:
        check(any(lo<=pc<hi for lo,hi in spans),'Invalid new marker')
        i,bit=divmod(pc-FIRST,8)
        check(not bits[i] & 1<<bit,'Repeated new marker')
        bits[i]|=1<<bit
    return reader(base)+[(TABLE,bytes(bits))]


def build(base):
    return yew.join(base,base,edits(base))


def relocate(base):
    """Exercise three existing Help scripts in real windows without introducing a new translation."""
    source=p.h.event(p.l.read())
    start=0x4d8248
    delta=start-p.h.FIRST
    payload=dict(source['edits'])[p.h.FIRST]
    check(any(a<=start and start+len(payload)<b for a,b in free(base)) and
          base[p.h.FIRST:p.h.FIRST+len(payload)]==payload,'Unexpected Help source or storage')
    marks=[pc+delta for pc in source['marks']]
    changes=edits(base,marks)+[(start,payload)]
    for n,(lo,hi) in source['events'].items():
        slot=p.w.w.f.slot(n)
        fmt=p.w.w.f.event_direct.SLOT
        check(fmt.unpack_from(base,slot)==(lo&65535,0x55,hi&65535),'Changed original Help')
        changes.append((slot,fmt.pack((lo+delta)&65535,0x4d,(hi+delta)&65535)))
    return yew.join(base,base,changes),marks


def validate_layer(base,parent,info):
    """Check a plain 4D script layer before combining it with other translations."""
    spans=free(base)
    if any(parent[at:at+len(raw)]!=raw for at,raw in reader(base)):
        from . import primula
        primula.check_reader(parent)
    return validate_scripts(base,parent,info,spans,FIRST,TABLE,SIZE)


def validate_scripts(base,parent,info,spans,first,table,size_bytes):
    """Check selectors, payload boundaries and consumed-byte maps in a plain field pool."""
    from . import event_direct
    events=info['events']
    writes=dict(info['edits'])
    check(events and len(writes)==len(info['edits']),'Missing scripts or repeated write')
    # The event compiler owns a single NUL separator after each exclusive end.
    limit=first
    expected={}
    covered=set()
    for n,(lo,hi)in sorted(events.items(),key=lambda item:item[1]):
        check(0<=n<3072 and limit<=lo<hi and any(a<=lo<hi<b for a,b in spans),'Invalid script range')
        slot=p.w.w.f.slot(n)
        check(writes.pop(slot,None)==event_direct.SLOT.pack(lo&65535,first>>16,hi&65535),
              'Selector disagrees with script')
        covered.update(range(lo,hi))
        if not expected or lo!=limit or lo in writes:
            start=lo
            check(start%8==0 and start in writes,'Unaligned or missing script group')
        limit=hi+1
        expected[start]=limit
    bits=bytearray(size_bytes)
    for pc in info['marks']:
        check(pc in covered,'Glyph outside scripts')
        byte,bit=divmod(pc-first,8)
        check(not bits[byte]&(1<<bit),'Repeated glyph')
        bits[byte]|=1<<bit
    for start,end in expected.items():
        data=writes.pop(start)
        check(len(data)==end-start and parent[start:end]==base[start:end],'Occupied script bytes')
        for a,b in events.values():
            if start<=a<b<end:
                check(data[b-start]==0,'Changed separator')
        for pc in info['marks']:
            if start<=pc<end:
                check(0x50<=data[pc-start]<=0x5f,'Glyph points at a control byte')
        at=(start-first)//8
        size=(end-start+7)//8
        check(not any(parent[table+at:table+at+size]) and writes.pop(table+at,None)==bytes(bits[at:at+size]),
              'Occupied or incorrect glyph map')
    check(not writes,'Unrelated edits in plain dialogue')
    return sum(b-a for a,b in expected.items())
