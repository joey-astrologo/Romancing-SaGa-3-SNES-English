"""Additional ordinary field script bank at 73, on the Daisy ExHiROM."""
from functools import lru_cache
import re
from . import cosmos as c, daisy as b
from .remaster import check

r,h,f=c.r,c.h,c.n.a.f
ROOT=r.WORK/'larkspur-pool'
SHA='378c1769021f0b72e5cfe387c1d5d01f612bf06c59c2aa6d07e19d0400f901d1'
FIRST,STOP=0x730000,0x740000
TABLES=(0x720d80,0x723ce0,0x72cad0,0x72e7a0)
CODE=0x746ee0
BRANCH=c.CODE+3
BLOCKS=tuple((a,2048)for a in TABLES)+((CODE,96),)
# The first two Help placements cross bitmap slices. The last uses the fourth.
STARTS={'low':0x733d00,'middle':0x737f80,'high':0x73c300}


@lru_cache(maxsize=1)
def free(base):
    check(r.sha(base)==b.SHA,'Expected Daisy')
    c.p.check_reader(base)
    check((FIRST>>16)&1 and base[0x415841:0x415849]==h('8901 f0f8 5c002054'),'Odd bank dispatch required')
    raw=r.rom_bytes()
    for a,n in ((FIRST,65536),(0x720000,65536),(CODE,96)):
        orig=a-0x400000
        check(base[a:a+n]==raw[orig:orig+n],f'In use at {a:X}')
    active=bytearray([1])*65536
    for image in (base,raw):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x72\x74\x73]))',image,re.S):
            pc=int.from_bytes(m[1],'little')
            if BRANCH-8<=pc<=BRANCH+8:
                check(image is base and pc==c.CODE and m.start()==c.HOOK+0x9b and image[m.start()]==0x5c,
                      'Different Cosmos entry')
            check(not any(a-8<=pc<a+n+8 for a,n in BLOCKS),f'Possible operand {pc:X}')
            lo,hi=max(pc-FIRST-8,0),min(pc-FIRST+9,65536)
            if lo<hi:
                active[lo:hi]=bytes(hi-lo)
    for n in range(3072):
        lo,bank,end=f.event_direct.SLOT.unpack_from(base,f.slot(n))
        check(not(0x56<=bank<0xef and bank!=0x75),f'Active reader miss {n:X}')
    return tuple((FIRST+((m.start()+7)&~7),FIRST+(m.end()&~7))for m in re.finditer(b'\x01{80,}',active))


def reader(base):
    free(base)
    # Only the CMP #75 mismatch moves. A high depth in 75 retains its own
    # SEP/JML rejection at 74:6ECC. Never spend extra clocks on a legacy hit.
    check(base[BRANCH-3:BRANCH+1]==h('c975 d02a'),'Unknown Cosmos branch')
    def load(index):
        # X is the consumed byte offset divided by eight, even at $FFFF.
        return h('bf')+(TABLES[index]-index*2048).to_bytes(3,'little')+h('5c240b6b')
    body=(h('c973 d0')+bytes([(c.CODE+46)-(CODE+4)&255])+
          h('c220 a58d c91000 b0')+bytes([(c.CODE+44)-(CODE+13)&255])+
          h('a578 3a da 4a4a4a aa e220 e00010 b015 e00008 b008')+load(0)+load(1)+
          h('e00018 b008')+load(2)+load(3))
    check(len(body)==70 and CODE+4+body[3]-256==c.CODE+46 and CODE+13+body[12]-256==c.CODE+44,
          'Invalid new rejection target')
    return [(BRANCH,bytes([CODE-(BRANCH+1)])),(CODE,body)]


def edits(base,marks=()):
    spans=free(base)
    masks=bytearray(8192)
    for pc in marks:
        check(any(a<=pc<z for a,z in spans),'Invalid 73 marker')
        byte,bit=divmod(pc-FIRST,8)
        check(not masks[byte]&(1<<bit),'Duplicate 73 marker')
        masks[byte]|=1<<bit
    return reader(base)+[(pc,bytes(masks[i*2048:i*2048+2048]))for i,pc in enumerate(TABLES)]


def check_reader(cart):
    base=b.read()
    check(cart[0x415841:0x415849]==base[0x415841:0x415849],'Changed odd-bank filter')
    # Oxalis assigns four non-field selectors to the separate FF:39E9
    # renderer. Exempt only its exact entries after verifying that renderer.
    first=f.slot(0x805)
    if cart[first+2]==0x59:
        from . import prologue
        for a,data in prologue.layout(prologue.base.read()).items():
            check(cart[a:a+len(data)]==data,'Changed prologue at %06X'%a)
        cart=cart[:first]+bytes(20)+cart[first+20:]
    for n in range(3072):
        bank=cart[f.slot(n)+2]
        check(not(0x56<=bank<0xef and bank not in (0x73,0x75)),f'New unhandled bank at {n:X}')
    for a,raw in reader(base):
        check(cart[a:a+len(raw)]==raw,'Changed 73 reader')
    # Require the original verifier to accept all prior instructions, with
    # the single checked displacement compared against its former value.
    c.p.check_reader(cart[:BRANCH]+base[BRANCH:BRANCH+1]+cart[BRANCH+1:])


def validate(cart,marks):
    check_reader(cart)
    for a,raw in edits(b.read(),marks):
        check(cart[a:a+len(raw)]==raw,'Changed 73 bitmap or reader')


def build(base):
    return c.q.yew.join(base,base,edits(base))


@lru_cache(maxsize=1)
def help_data():
    return c.q.p.h.event(c.q.p.l.read())


def relocate(base,start):
    """Copy the three existing government Help entries intact."""
    info=help_data()
    delta=start-c.q.p.h.FIRST
    body=dict(info['edits'])[c.q.p.h.FIRST]
    check(any(a<=start and start+len(body)<=z for a,z in free(base))and
          base[c.q.p.h.FIRST:c.q.p.h.FIRST+len(body)]==body,'Changed original Help or bad destination')
    marks=[pc+delta for pc in info['marks']]
    changes=edits(base,marks)+[(start,body)]
    for n,(lo,end)in info['events'].items():
        slot=f.slot(n)
        fmt=f.event_direct.SLOT
        check(fmt.unpack_from(base,slot)==(lo&65535,0x55,end&65535),'Changed Help selector')
        changes.append((slot,fmt.pack((lo+delta)&65535,0x73,(end+delta)&65535)))
    return c.q.yew.join(base,base,changes),marks


def images():
    base=b.read()
    blank=build(base)
    full=c.q.yew.join(blank,blank,[(a,b'\xff'*2048)for a in TABLES])
    return {'before':(base,[]),'empty':(blank,[]),'full':(full,range(FIRST,STOP)),
            **{tag:relocate(base,start)for tag,start in STARTS.items()}}


def map_edits(parent,first,end,marks):
    """Map [first,end) glyphs plus one NUL, splitting runs at bitmap boundaries."""
    return map_many(parent,[(first,end,marks)])


def map_many(parent,spans):
    """Validate the reader and load the original mirror once for an entire batch."""
    from . import story_space
    story_space.check_reader(parent)
    base=b.read()
    edits=[]
    stop=FIRST
    for first,end,marks in sorted(spans,key=lambda item:item[0]):
        check(first>=stop,'Overlapping script markers')
        edits.extend(_map_span(parent,base,first,end,marks))
        stop=(end+8)&~7
    return edits


def _map_span(parent,base,first,end,marks):
    check(first%8==0 and any(a<=first<end<z for a,z in free(base)),'Misaligned or unsafe script')
    check(parent[first:end+1]==base[first:end+1],'Script bytes already in use')
    data=bytearray((end+1-first+7)//8)
    for pc in marks:
        check(first<=pc<end,'Glyph outside script')
        byte,bit=divmod(pc-first,8)
        check(not data[byte]&(1<<bit),'Repeated glyph')
        data[byte]|=1<<bit
    result=[]
    cursor=0
    while cursor<len(data):
        quarter,idx=divmod((first-FIRST)//8+cursor,2048)
        size=min(2048-idx,len(data)-cursor)
        a=TABLES[quarter]+idx
        check(parent[a:a+size]==bytes(size),'Occupied marker bytes')
        result.append((a,bytes(data[cursor:cursor+size])))
        cursor+=size
    return result
