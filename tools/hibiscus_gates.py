"""Only enter a relocated completion or crisis after its native conditions pass."""
import re
import struct
from . import sundew as s,hibiscus_products as products,hibiscus_threats as threats,name_entry
from .remaster import check

r,q,h,g=s.r,products.q,products.h,products.g
ROOT=r.WORK/'hibiscus/gates'
FIRST=0x6b0900
FALLBACK=0x6b083b
PARENT='3c8607d7936cd9250c2f5c5170cf3d3dae67f9804c562728042f74cb053db608'
OFFSETS={0x90c:25,0x90d:25,0x959:11,0x95b:14,0x95c:14,0x95d:14,0x95e:21}
RECORDS=(*products.RECORDS,*threats.RECORDS)
CALLERS=(0x3b1c57,0x3b3407,0x3b68e2,0x3c3106,0x3c3238,0x3c55b4)


def native_calls(cart):
    return tuple(i for n,_,a,b in g.sfc.event_ranges(r.rom_bytes())for i in range(a,b)if cart[i:i+2]==h('4f5c'))


def event(cart):
    check(r.sha(cart)==PARENT,'Expected Sundew')
    stock=r.rom_bytes()
    check(cart[FIRST:FIRST+256]==cart[FIRST-0x400000:FIRST+256-0x400000]==
          stock[FIRST-0x400000:FIRST+256-0x400000],'Occupied gate storage')
    check(cart[FALLBACK:FALLBACK+4]==h('5c8c1cc0')and native_calls(cart)==CALLERS,'Changed 4F5C chain')
    check(cart[0x1bdd:0x1c29]==stock[0x1bdd:0x1c29]and
          cart[0x2095:0x20ac]==stock[0x2095:0x20ac],'Changed native handlers')
    check(not re.search(rb'[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].\x09\x6b',cart,re.S),'Gate reference')
    for n in range(3072):
        l,b,u=g.engine.event_direct.SLOT.unpack_from(cart,g.home.slot(n))
        check(b!=0x6b or u<0x900 or l>=0xa00,'Shared reader space')
    events,marks,edits,rows={},[],[],{}
    native={n:(u,v)for n,_,u,v in g.sfc.event_ranges(stock)}
    for info in (products.event(s.m.read()),threats.event(s.v.read())):
        q.validate_layer(q.p.read(),cart,info)
        marks.extend(info['marks'])
        events.update(info['events'])
        for at,raw in info['edits']:
            if at in [g.home.slot(n)for n in OFFSETS]:
                check(cart[at:at+5]==bytes(5),'Already redirected')
                continue
            edits.append((at,raw))
    code=name_entry.assemble('hibiscus_gates')
    check(len(code)<=128 and code.endswith(h('5c8c1cc0')),'Bad dispatch')
    table=bytearray()
    for n,delta in OFFSETS.items():
        start,stop=native[n]
        lo,hi=events[n]
        body=next(raw[lo-at:hi-at]for at,raw in edits if at<=lo<at+len(raw))
        check(body[:delta+2]==cart[start:start+delta+2]==stock[start:start+delta+2]and
              body[delta:delta+2]==h('4b00'if n<=0x90d else'0961'),'Unexpected native gate')
        at=start+delta
        row=(at+1&65535,stop&65535,n,lo+delta&65535,hi&65535,*( (1,1)if n<=0x90d else(2,3)))
        rows[n]=row
        table.extend(struct.pack('<5HBB',*row))
        edits.append((at,h('4f5c')))
    edits.extend([(FALLBACK,h('5c00096b')),(FIRST,code),(FIRST+128,bytes(table))])
    return dict(events={0x915:events[0x915]},redirected={n:events[n]for n in OFFSETS},marks=marks,
                edits=sorted(edits),rows=rows,fallback=FIRST+len(code)-4)


def build(cart):
    return q.yew.join(cart,cart,event(cart)['edits'])


SHA='2901d9d769f1ca37740c1c6c59eb0f2d43dff999cb3df4cbca2b6b491b9bbf77'


def read(root=ROOT):
    image=(root/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Different government gate image')
    return image


def capture(root,cart,*,previous=None,purchases=True):
    from . import hibiscus_development_check as dev
    trials={'trial':cart}
    if previous is not None:
        trials['control']=previous
    threats.run.batch(root/'crisis',{'trial':cart},threats.run.cases())
    threats.run.boundaries(root/'crisis',{'trial':cart})
    products.run.record(root/'products',trials,products.run.cases())
    products.run.taps(root/'products',trials)
    if purchases:
        dev.capture(root/'development',cart)


def replay(root):
    """Record a fresh standalone proof, including the extended outpost fight."""
    from . import marigold_council,hibiscus_policy_run,hibiscus_gates_probe
    a=s.read()
    cart=build(a)
    check(r.sha(cart)==SHA,'Wrong cartridge for government')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    marigold_council.fight(root/'fight',cart)
    marigold_council.verify(root/'fight',cart)
    capture(root,cart,previous=a)
    hibiscus_gates_probe.probe(root/'guard',cart,event(a))
    hibiscus_policy_run.markers(root,cart)
