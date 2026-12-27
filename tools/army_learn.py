"""Strategy awards selected by C3:4518, including the special secondary pool."""
from functools import lru_cache
from . import scilla as base
from .remaster import check
calls,r,live=base.calls,base.r,base.live
t,src,raw=calls.t,calls.src,calls.raw
ROOT=r.WORK/'army-learn'


def pools(cart):
    check(cart[0x3459e:0x345a5]==raw('a632bf39d5ef85') and
          cart[0x34610:0x34616]==raw('bf3cd5ef8536') and
          cart[0x34697:0x3469d]==raw('bf5cd5ef854a'),'Award selectors')
    counts=cart[0x2fd539:0x2fd53c]
    check(counts==bytes([13,11,10]),'Category sizes')
    groups={}
    for i,n in enumerate(counts):
        p=0x2fd53c+16*i
        groups[43+i*2]=set(cart[p:p+n])
        groups[44+i*2]=set(cart[p+n:p+16])
    # The separate $7F63 selector in 4684 also sends the chosen entry
    # from the last group to 48. Include every position in that group.
    groups[48]|=groups[47]
    check(sorted(groups[43])==t.a.POOL,'Attack selector')
    return groups


def names(cart):
    orders=calls.names(cart)[67]
    forms=t.f.names(cart)
    return {k:orders[k]if k<96 else forms[k-95]for k in set.union(*pools(cart).values())}


@lru_cache(None)
def defaults():
    cart=base.read()
    return [cart[p:p+8]for p in range(0x3d1480,0x3d14c0,8)]


def setup(ident,ptr):
    i,k=divmod(ident%65536,256)
    t.v.ctypes.memmove(ptr+0x34a,bytes([k]),1)
    hero=ident//65536
    if hero:
        actor=(hero-1)%8
        for off in (0xf000,0x16f04):
            t.v.ctypes.memmove(ptr+off,bytes([actor]),1)
        name=defaults()[actor]if hero<9 else t.v.name_entry.encode('WWWWWWWW'if hero==9 else 'I       ')
        t.v.ctypes.memmove(ptr+0xf300,name,8)
    return i


def samples(key):
    groups=pools(base.read())
    if key=='probe':
        return {i*256+min(ks):[44,168]for i,ks in groups.items()}
    if key=='buttons':
        return {i*256+k:[168,214]for i,k in [(43,99),(44,44),(45,26),(46,21),(47,106),(48,106)]}
    if key=='matrix':
        return {i*256+k:[44,168] for i,ks in groups.items()for k in ks}
    if key=='leaders':
        return {65536*h+256*i+min(groups[i]):[44,168] for h in range(1,11)for i in (43,45,47)}
    raise ValueError(key)


def trace(i,tick,ram):
    if tick<48 or 103<tick<166:
        print(i,tick,ram[0x3d6:0x3d9][::-1].hex(),ram[0x1c95b:0x1c95d][::-1].hex(),
              ram[0x34a],ram[0xf000],ram[0x16f04],ram[0xf300:0xf308].hex(),ram[0x3db],ram[0x3dc])


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_learn')


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),inspect=trace if key=='probe' else None,setup=setup,
           advance=lambda i,tick:key=='buttons' and 177<=tick<182)
