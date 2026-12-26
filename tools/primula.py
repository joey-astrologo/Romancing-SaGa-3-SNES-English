"""Second expansion pool for ordinary field dialogue using the Quince marker format."""
import re
from . import jonquil as j, quince as q
from .remaster import check

r,h=j.r,q.h
ROOT=r.WORK/'primula'
FIRST,STOP=0x4f1000,0x500000
TABLE,SIZE=0x7441d0,(STOP-FIRST)//8
HOOK=q.HOOK
READER=HOOK+0xd8


def free(base):
    stock=r.rom_bytes()
    check(r.sha(base)==j.SHA,'Expected Jonquil')
    for start,size in ((FIRST,STOP-FIRST),(TABLE,SIZE)):
        offset=start-0x400000
        check(base[start:start+size]==stock[offset:offset+size],'Occupied Primula mirror')
    avail=bytearray([1])*(STOP-FIRST)
    for image in (stock,base):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x4f\x54\x74]))',image,re.S):
            pc=int.from_bytes(m[1],'little')
            check(not(TABLE-8<=pc<TABLE+SIZE+8 or HOOK+0x4e<=pc<=HOOK+0x5e or
                      HOOK+0xbf<=pc<HOOK+256),'Possible Primula operand '+hex(pc))
            lo,hi=max(0,pc-FIRST-8),min(len(avail),pc-FIRST+9)
            if lo<hi:
                avail[lo:hi]=bytes(hi-lo)
    for n in range(3072):
        lo,bank,hi=q.p.w.w.f.event_direct.SLOT.unpack_from(base,0x410000+n*5)
        check(bank!=0x4f and (bank!=0x74 or hi<TABLE&65535 or lo>=TABLE%65536+SIZE),
              'Active Primula selector')
    return tuple((FIRST+((m.start()+7)&~7),FIRST+(m.end()&~7))for m in re.finditer(b'\x01{80,}',avail))


def reader(base):
    check(r.sha(base[HOOK:HOOK+256])=='afdedd5e6ac6dcb199785d164f73f3465bbf60b061a93b00c56062ba0962aa6b',
          'Changed Jonquil dispatcher')
    # Move the bank 4D comparison forward one byte into the old NOP.
    # Its taken and untaken paths keep the same page and instruction sizes.
    entry=h('c94f d0b9 800b c94d d0f6 4ca020')
    # A 16-bit depth >=16 or a consumed offset below $1000 exits at 54:2082.
    # Use the entire offset as the bit index, biasing the base of LDA long,X.
    code=h('c220 a58d c91000 b0a1 a578 3a c90010 9099 da 4a4a4a aa e220 bf')
    code+=(TABLE-(FIRST&65535)//8).to_bytes(3,'little')+h('5c1f5841')
    check(len(entry)==13 and len(code)==32,'Primula bounds')
    return [(HOOK+0x56,h('76')),(HOOK+0xc7,entry),(READER,code)]


def edits(base,marks=()):
    spans=free(base)
    bits=bytearray(SIZE)
    for pc in marks:
        check(any(a<=pc<b for a,b in spans),'Invalid Primula glyph')
        i,bit=divmod(pc-FIRST,8)
        check(not bits[i] & 1<<bit,'Repeated Primula glyph')
        bits[i]|=1<<bit
    return reader(base)+[(TABLE,bytes(bits))]


def build(base):
    return q.yew.join(base,base,edits(base))


def relocate(base):
    """Move three existing government Help entries for an isolated reader trial."""
    p=q.p
    source=p.h.event(p.l.read())
    start=0x4f83c8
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
        changes.append((slot,fmt.pack((lo+delta)&65535,0x4f,(hi+delta)&65535)))
    return q.yew.join(base,base,changes),marks


def check_reader(cart):
    """Require the full dispatcher, including the earlier Quince paths."""
    base=j.read()
    expected=bytearray(base[HOOK:HOOK+256])
    for at,raw in reader(base):
        expected[at-HOOK:at-HOOK+len(raw)]=raw
    if cart[HOOK:HOOK+256]!=expected:
        from . import primula_names as live
        live.check_installed(cart)
        expected[live.EXIT-HOOK:live.EXIT-HOOK+4]=h('5c240b6b')
        if cart[HOOK:HOOK+256]!=expected:
            from . import cosmos
            for at,data in cosmos.reader(cosmos.n.read()):
                if HOOK<=at<HOOK+256:
                    expected[at-HOOK:at-HOOK+len(data)]=data
                else:
                    check(cart[at:at+len(data)]==data,'Changed Cosmos reader')
        check(cart[HOOK:HOOK+256]==expected,'Missing Quince reader or Primula dispatcher')


def install(cart):
    """Overlay the empty reader only on a parent retaining both pristine mirrors."""
    base=j.read()
    check(cart[HOOK:HOOK+256]==base[HOOK:HOOK+256] and cart[FIRST:STOP]==base[FIRST:STOP],
          'Different dispatcher or occupied 4F storage')
    image=q.yew.join(cart,base,edits(base))
    check_reader(image)
    return image


def validate_layer(parent,info):
    check_reader(parent)
    base=j.read()
    return q.validate_scripts(base,parent,info,free(base),FIRST,TABLE,SIZE)
