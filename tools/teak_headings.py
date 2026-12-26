"""Live header and assets title for Pidona’s Company suffix."""
import re
from concurrent.futures import ThreadPoolExecutor
from . import teak_president as t, gentian as parent
from .remaster import check

r,v,n,h=t.r,t.v,t.n,t.h


def build(cart):
    base=t.build(cart)
    code=n.assemble('teak_president',defines=['COMPANY'])
    check(len(code)<512,'Label code size')
    check(cart[0x6cb900:0x6cbb00]==r.rom_bytes()[0x2cb900:0x2cbb00],'Busy header storage')
    for image in (cart,r.rom_bytes()):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6c))',image,re.S):
            check(not 0x6cb8f8<=int.from_bytes(m[1],'little')<0x6cbb08,'Potential header operand')
    for lo,bank,hi in v.event_direct.SLOT.iter_unpack(cart[0x410000:0x413c00]):
        check(bank!=0x6c or lo>=0xbb00 or (hi or 65536)<=0xab00,'Overlapping event')
    for a in (0x47d90,0x4c3c5):
        check(cart[a:a+23]==h('a900f3a27e0820fb3918ad94fa290f0069ad0020a83a60'),'Different title call')
    return v.yew.join(base,base,[(0x47d90,h('5c00b96c')),(0x4c3c5,h('5c40b96c')),
                               (0x6cb660,n.encode(' Company')),(0x6cb900,code)])


if __name__=='__main__':
    a=build(parent.read())
    folder=v.t.ROOT/'question'/r.sha(a)[:8]
    print(folder,flush=True)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(lambda item:t.capture(folder/item[0],a,item[1]),[('julian',None),('wide','WWWWWWWW'),('one','I'),('add','JulianA')]))
