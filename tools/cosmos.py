"""Private third field pool experiment on the untouched 75 mirror."""
import re
from . import nigella as n
from .remaster import check

p=n.a.p
r,q,h=p.r,p.q,p.h
ROOT=r.WORK/'cosmos'
HOOK=p.HOOK
FIRST,STOP=0x750000,0x760000
LOW,HIGH=0x74ac50,0x71ad10
CODE=0x746ea0


def free(base):
    stock=r.rom_bytes()
    check(r.sha(base)==n.SHA,'Expected Nigella')
    regions=((LOW,4096),(HIGH,4096),(CODE,64))
    for start,size in (*regions,(FIRST,65536)):
        off=start-0x400000
        check(base[start:start+size]==stock[off:off+size],f'Occupied mirror {start:x}')
    avail=bytearray([1])*65536
    for image in (stock,base):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..[\x54\x71\x74\x75]))',image,re.S):
            pc=int.from_bytes(m[1],'little')
            check(not any(a-8<=pc<a+size+8 for a,size in regions+((HOOK+0x4b,4),(HOOK+0x9b,4))),
                  f'Possible long operand {pc:x}')
            lo,hi=max(0,pc-FIRST-8),min(len(avail),pc-FIRST+9)
            if lo<hi:
                avail[lo:hi]=bytes(hi-lo)
    for idx in range(3072):
        lo,bank,hi=n.a.f.event_direct.SLOT.unpack_from(base,n.a.f.slot(idx))
        check(bank!=0x75 and all(bank!=a>>16 or hi<a%65536 or lo>=a%65536+size for a,size in regions),
              'Occupied script bank')
    return tuple((FIRST+((m.start()+7)&~7),FIRST+(m.end()&~7))for m in re.finditer(b'\x01{80,}',avail))


def reader(base):
    check(r.sha(base[HOOK:HOOK+256])=='8ebfa4763701ffc5d2c85df8f227940b562c258371d94969cfd351f6967c8c20',
          'Unknown dispatch')
    # Carry survives the BNE after CMP #$EF. Banks above EF still take
    # one two-cycle instruction and a taken branch to the old exit.
    # Only the unused $56..$EE miss goes to the extra bank check.
    code=h('c975 d0 2a c220 a58d c91000 b01f a578 3a da 4a4a4a aa e220 e00010 b008 bf')
    # Use the established live-name path for both halves.
    code+=LOW.to_bytes(3,'little')+h('5c240b6b bf')+(HIGH-0x1000).to_bytes(3,'little')
    code+=h('5c240b6b e220 5c105bfa')
    check(code[4+code[3]:]==h('5c105bfa')and code[13+code[12]:]==h('e2205c105bfa'),'Reader branches')
    return [(HOOK+0x4b,h('904e b0f8')),(HOOK+0x9b,h('5c')+CODE.to_bytes(3,'little')),(CODE,code)]


def edits(base,marks=()):
    spans=free(base)
    bits=bytearray(8192)
    for pc in marks:
        check(any(a<=pc<b for a,b in spans),'Invalid 75 marker')
        i,k=divmod(pc-FIRST,8)
        check(not bits[i]&(1<<k),'Repeated 75 marker')
        bits[i]|=1<<k
    return reader(base)+[(LOW,bytes(bits[:4096])),(HIGH,bytes(bits[4096:]))]


def relocate(base,start):
    """Move the same three existing Help scripts to either half of bank 75."""
    info=q.p.h.event(q.p.l.read())
    delta=start-q.p.h.FIRST
    payload=dict(info['edits'])[q.p.h.FIRST]
    check(any(a<=start and start+len(payload)<b for a,b in free(base))and
          base[q.p.h.FIRST:q.p.h.FIRST+len(payload)]==payload,'Wrong Help source or storage')
    marks=[pc+delta for pc in info['marks']]
    changes=edits(base,marks)+[(start,payload)]
    for idx,(lo,hi)in info['events'].items():
        slot=n.a.f.slot(idx)
        fmt=n.a.f.event_direct.SLOT
        check(fmt.unpack_from(base,slot)==(lo&65535,0x55,hi&65535),'Different Help')
        changes.append((slot,fmt.pack((lo+delta)&65535,0x75,(hi+delta)&65535)))
    return q.yew.join(base,base,changes),marks


def images():
    base=n.read()
    blank=q.yew.join(base,base,edits(base))
    full=q.yew.join(blank,blank,[(a,b'\xff'*4096)for a in (LOW,HIGH)])
    return dict(before=(base,[]),empty=(blank,[]),full=(full,range(FIRST,STOP)),
                lower=relocate(base,0x753c80),upper=relocate(base,0x759828))
