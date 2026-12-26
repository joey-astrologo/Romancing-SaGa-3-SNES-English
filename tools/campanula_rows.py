"""Partition sword readers by command row, keeping Khalid's earlier list intact."""
import re
from . import campanula as c
from .remaster import check

r,h=c.r,c.h
CANDIDATE='a75f47e23e3d05a4e644e2e6ce0bbb43b33682faa1457906fc7d93035b1b8e5f'


def guard(img):
    check(img[0x2d62b0:0x2d6340]==r.rom_bytes()[0x2d62b0:0x2d6340]==b'\xff'*144,'FastROM extension occupied')
    check(img[0x68c2d8:0x68c300]==img[0x28c2d8:0x28c300]==r.rom_bytes()[0x28c2d8:0x28c300] and
          r.sha(img[0x68c2d8:0x68c300])=='6169b729fa379678b1a4de78d9277467e3c0f405d6e191bd700c669b857540e5',
          'Dispatch mirror occupied')
    areas=((0xed62b0,0xed6340),(0x68c2d8,0x68c300))
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x68\xed]))',img,re.S):
        check(not any(a<=int.from_bytes(match[1],'little')<b for a,b in areas),'Earlier direct reader')
    for start,bank,end in c.d.a.f.event_direct.SLOT.iter_unpack(img[0x410000:0x413c00]):
        check(not any((bank<<16|start)<b and (bank<<16)+(end or 65536)>a for a,b in areas),'Field collision')
    check(all(a.to_bytes(3,'little')not in img for a,b in areas),'Earlier dispatch entry')


def edits(img):
    guard(img)
    old=dict(c.edits(img))
    # The previous Copy of Aim must include the bank byte of JML 6D:8114.
    block=old[0x2d6270]
    check(block[32:55]==img[0x19e503:0x19e51a]and block[54]==0x6d,'Incomplete Aim continuation')
    entry=old.pop(0x19e50b)
    gate=img[0x19e503:0x19e50b]+entry
    check(gate[0x19:0x1e]==h('c97528900a'),'Changed source interval')
    old[0x19e50b]=entry[:17]+h('c97428f00a')+entry[22:]
    # The original first-row FD check stays in front of the item dispatch.
    # Other rows test FD at their specific readers. The time saved before
    # those readers pays for splitting off the fourth command.
    del old[0x68c283]
    old[0x68c206]=h('a52a d071 a5ac c9fd d067')
    old[0x68c27b]=h('c903 f003 4cd8c2 5cb062ed')
    old[0x68c2d8]=h('af1bd57e c94a f0cc b01e c93c f0e5 c220 a580 c90700 5ce90eea')
    # Rejoin the original palace and square branches on the same clocks.
    # Keep the earlier width exits for the higher spell and bow sources.
    branch=bytearray(h('c220af1bd57e c94a0bf000 c93c0bf000 2480')+block[2:32]+gate)
    off=branch.index(h('b01b'))
    branch[off+1]=len(branch)-off-2
    branch+=h('eaea5c40a56a')
    branch[10]=len(branch)-11
    branch+=h('24802480800080008000ea5c1c8668')
    branch[15]=len(branch)-16
    branch+=h('24808000800080005c108268')
    check(len(branch)<=144 and all(branch[k]<128 for k in (10,15,off+1)),'Dispatch branch out of range')
    old[0x2d62b0]=bytes(branch)
    # B restores Artful Slash on row four except on the two special menu
    # readers, and Brusque Slice on row three through event low byte 4A.
    old[0x6a9b80]=h('c96a28d010 af1bd57e c94a0bf018 c93c0bf013 800c '
                    'af1bd57e29ff00c94b00b005 a5aa4c009a 68285cdaaafe')
    changes=sorted(old.items())
    check(all(a+len(raw)<=b for (a,raw),(b,_)in zip(changes,changes[1:])),'Overlapping command changes')
    return changes


def apply(img):
    return c.d.p.d.yew.join(img,img,edits(img))
