"""Additional story storage for long Phase 5 scenes on the Elder cartridge."""
from dataclasses import dataclass
from functools import lru_cache
import re
from . import elder as base,larkspur_pool as previous,event_direct
from .remaster import check
from .story_images import PAPAYA

r,h=base.r,bytes.fromhex
ROOT=r.WORK/'field-space'
BRANCH=0x746ee3
CODE=0x746f30


@dataclass(frozen=True)
class Region:
    FIRST:int
    STOP:int
    TABLE:int

    @property
    def SIZE(self):
        return (self.STOP-self.FIRST)//8

    def free(self,cart):
        if self in EXTRA.values():
            check(r.sha(cart)==PAPAYA.SHA,'Expected Papaya')
            return extra_gaps()[self.FIRST]
        check(r.sha(cart)==base.SHA,'Unexpected field allocation parent')
        return gaps()[self.FIRST]


REGIONS={f'{a>>16:02X}':Region(a,z,t) for a,z,t in (
    (0x610000,0x615800,0x4c4d40),
    (0x670000,0x674400,0x4cb380),
    (0x6d0000,0x6d3d40,0x4cd3b0),
    (0x71c000,0x720000,0x72a810),
    (0x7d0000,0x7d5900,0x4c66a0))}
BANKS={p.FIRST>>16 for p in REGIONS.values()}


# Papaya's even-bank rejection is separate from the old 42 and 44 tests.
# The 46/48/4A areas start above the complete Help atlas.
EVEN_GATE=0x415844
EVEN_CODE=0x747010
EXTRA={f'{a>>16:02X}':Region(a,z,t) for a,z,t in (
    (0x46b000,0x470000,0x7ad350),
    (0x489800,0x490000,0x627c20),
    (0x4aa800,0x4b0000,0x6e8f10),
    (0x56c000,0x570000,0x748c48),
    (0x620000,0x624e00,0x7ae210),
    (0x6cc000,0x6d0000,0x747400),
    (0x740000,0x743c00,0x7294c0),
    (0x7a0000,0x7a4800,0x7aa620))}
EXTRA_BANKS={p.FIRST>>16 for p in EXTRA.values()}


def dispatch(regions):
    """A contains the bank. Each path rejects reads outside its own interval."""
    # A failed depth or range check restores the original 8-bit miss path.
    body=bytearray()
    for region in regions.values():
        a,z=region.FIRST,region.STOP
        bank=a>>16
        check(0x46<=bank<0x7e and (a>>16)==(z-1)>>16 and (a&65535==0 or z&65535==0),'Bank bounds')
        # Cursor points one byte beyond the consumed command, and can wrap.
        edge=h('c9')+((a|z)&65535).to_bytes(2,'little')+bytes([0x90 if a&65535 else 0xb0])
        hit=(h('da 4a4a4a aa e220 bf')+(region.TABLE-(a&65535)//8).to_bytes(3,'little')+h('5c240b6b'))
        bounds=h('a578 3a')+edge+bytes([len(hit)])
        test=h('c220 a58d c91000 b0')+bytes([len(bounds)+len(hit)])+bounds+hit+h('e220 5c105bfa')
        body+=bytes([0xc9,bank,0xd0,len(test)])+test
    body+=h('5c105bfa')
    return bytes(body)


def reader():
    check(0<=CODE-BRANCH-1<=127,'Reader branch')
    return [(BRANCH,bytes([CODE-BRANCH-1])),(CODE,dispatch(REGIONS))]


def even_reader():
    # Redirect only the taken BEQ to the four bytes where the superseded
    # EF test used to begin. Quince handles EF itself at 54:2008.
    # Test A explicitly because the BIT #1 at 41:5841 supplies only Z.
    code=h('c980 9004 5c105bfa')+dispatch(EXTRA)
    return [(EVEN_GATE,b'\x04'),(0x415849,h('5c')+EVEN_CODE.to_bytes(3,'little')),(EVEN_CODE,code)]


def expanded(cart):
    return cart[EVEN_GATE]==4


def regions(cart):
    return {**REGIONS,**EXTRA} if expanded(cart) else REGIONS if active(cart) else {}


@lru_cache(maxsize=1)
def extra_gaps():
    parent=PAPAYA.read()
    check_reader(parent)
    check(parent[0x415841:0x41584d]==h('8901 f0f8 5c002054 c91000b0') and
          parent[0x542004:0x54200d]==h('c9efd043c220a58dc9'),'Even-bank gate')
    return scan(parent,EXTRA,EVEN_CODE,len(even_reader()[-1][1]))


@lru_cache(maxsize=1)
def gaps():
    parent,stock=base.read(),r.rom_bytes()
    previous.check_reader(parent)
    check(parent[BRANCH-3:BRANCH+1]==h('c973d0ea'),'Bank 73 mismatch')
    return scan(parent,REGIONS,CODE,len(reader()[1][1]))


def scan(parent,regions,code,length):
    stock=r.rom_bytes()
    refs={int.from_bytes(m[1],'little') for c in (stock,parent) for m in
          re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](...))',c,re.S)}
    slots=list(event_direct.SLOT.iter_unpack(parent[0x410000:0x410000+event_direct.SIZE]))
    fixed=[(code,code+length)]+[(p.TABLE,p.TABLE+p.SIZE) for p in regions.values()]
    ranges=sorted(fixed+[(p.FIRST,p.STOP) for p in regions.values()])
    stop=0
    for a,z in ranges:
        check(stop<=a<z and parent[a:z]==stock[a-0x400000:z-0x400000],f'Occupied region {a:X}')
        check(all(k!=a>>16 for _,k,_ in slots),f'Selector bank {a:X}')
        if (a,z) in fixed:
            check(not any(a-8<=pc<z+8 for pc in refs),f'Reader or table operand {a:X}')
        stop=z
    result={}
    for p in regions.values():
        a,z=p.FIRST,p.STOP
        allowed=bytearray([1])*p.SIZE
        for pc in refs:
            if a-8<=pc<z+8:
                i,j=max(0,(pc-8-a)//8),min(p.SIZE,(pc+16-a)//8)
                allowed[i:j]=bytes(j-i)
        result[a]=tuple((a+8*m.start(),a+8*m.end())for m in re.finditer(b'\x01{10,}',allowed))
    return result


def install(cart):
    check(r.sha(cart)==base.SHA,'Unexpected story parent')
    gaps()
    edits=reader()+[(p.TABLE,bytes(p.SIZE)) for p in REGIONS.values()]
    return [(a,cart[a:a+len(raw)],raw)for a,raw in edits]


def expand(cart):
    check(r.sha(cart)==PAPAYA.SHA,'Unexpected expansion parent')
    extra_gaps()
    edits=even_reader()+[(p.TABLE,bytes(p.SIZE)) for p in EXTRA.values()]
    return [(a,cart[a:a+len(raw)],raw)for a,raw in edits]


def active(cart):
    return cart[BRANCH]==CODE-BRANCH-1


def check_reader(cart):
    if expanded(cart):
        extra_gaps()
        check(active(cart),'Missing prior reader')
        parent=PAPAYA.read()
        previous_image=bytearray(cart)
        for a,raw in even_reader():
            check(cart[a:a+len(raw)]==raw,'Changed even reader')
            previous_image[a:a+len(raw)]=parent[a:a+len(raw)]
        for i in range(0x410000,0x410000+event_direct.SIZE,5):
            if cart[i+2] in EXTRA_BANKS:
                previous_image[i:i+5]=bytes(5)
        cart=bytes(previous_image)
    if not active(cart):
        previous.check_reader(cart)
        return
    gaps()
    for a,raw in reader():
        check(cart[a:a+len(raw)]==raw,'Changed story reader')
    # Validate the old dispatch in isolation. The survey checks every new
    # selector against its actual region, allocations and marker coverage.
    prior=bytearray(cart)
    prior[BRANCH]=0xea
    for i in range(0x410000,0x410000+event_direct.SIZE,5):
        if cart[i+2] in BANKS:
            prior[i:i+5]=bytes(5)
    previous.check_reader(bytes(prior))


def merge(cart,initial,edits):
    """Overlay only initialized bitmap bytes. Keep the original guards for composition."""
    extra=r.sha(cart)==PAPAYA.SHA
    tables={p.TABLE:bytearray(p.SIZE) for p in (EXTRA if extra else REGIONS).values()}
    check(initial==(expand(cart) if extra else install(cart)),'Story initialization')
    result=[x for x in initial if x[0] not in tables]
    end=0
    for a,old,new in sorted(edits):
        check(end<=a and len(old)==len(new),'Overlapping field edits')
        end=a+len(new)
        for start,bits in tables.items():
            if start<=a<start+len(bits):
                check(end<=start+len(bits) and old==bytes(len(old)),'Marker edit')
                bits[a-start:end-start]=new
                break
        else:
            result.append((a,old,new))
    return result+[(a,cart[a:a+len(bits)],bytes(bits)) for a,bits in tables.items()]
