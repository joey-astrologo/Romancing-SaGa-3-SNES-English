"""Robin's right-aligned Lightspeed title in the Yarmouth square."""
from contextlib import closing
import re
import sqlite3
from . import redbud_wave_draw as draw, verbena, sage_actions as sage
from .remaster import check
q,r,h=sage.q,verbena.r,bytes.fromhex
ROOT=r.WORK/'verbena-speed'
SPARE=(0x6dae00,0x6db200,'a91dce77c87b56f140085504d302e50a12fd90e13261cb7e022705e93e3a759b')
GUARDS=(
    (0x5eea00,0x5eea40,'ad80c85502cdb6caa712d08123b136fe71446091b0d0e56622de92cdde18b90e'),
    (0x5edb00,0x5edb80,'743bb50e6d5639af57527daa0180768a1b53a54f00475e20ef4ec05d4f5060f3'),
    (0x2cc41,0x2cc90,'70d17454cfdfc35152ab2f8de361748e0714ef7e0745e99f6345cb6525ea40f0'),
    (0x5e62d0,0x5e62e6,'aa41007ba537afecdb94a71003384a85ff515cc84026ff1efebb03ba9ffa468c'))
ROW=(0,0x2b6c,0xfd,0x155b,0x105,0,0xb3c,10)
TITLE='Lightspeed'


def guard(image):
    for start,end,digest in (SPARE,*GUARDS):
        check(r.sha(image[start:end])==digest,'Occupied storage or different call path')
    lo,hi,_=SPARE
    a,b=lo-0x400000,hi-0x400000
    check(image[lo:hi]==image[a:b]==r.rom_bytes()[a:b],'Wrong mirror')
    for ptr in (lo,0x6daf00,0x5eea2d):
        check(ptr.to_bytes(3,'little')not in image,'Referenced battle storage')
    spans=((lo,hi),(0x5eea2d,0x5eea36))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x6d\x5e]))',image,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not any(start<=addr<end for start,end in spans),'Active far pointer')
    for j in range(0x410000,0x413c00,5):
        addr=int.from_bytes(image[j:j+3],'little')
        limit=addr+int.from_bytes(image[j+3:j+5],'little')
        check(not any(addr<end and limit>start for start,end in spans),'Overlapping event')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        data=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots WHERE category='skills' AND slot=94").fetchone()
        check(data==(0x3d2b6c,image[0x3d2b6c:0x3d2b76],'アクセルスナイパー','アクセルスナイパー',TITLE),'Changed action')


def mask():
    return q.a.pack(TITLE,136,(41,41))


DELAY=559222


def chunks(wait):
    # Sage checked actor 155B, bank, original position and source. A holds width.
    # Test only the 9-cell action. The separate 11-cell speech uses a different hook.
    gate=h('c90900 d013 af1bd57e c93c0b d00a a54b 29ff00 c90a00 f004 5c6ddb5e')
    body=h('da5a8b')
    for j in (0,1):
        body+=q.transfer(0xaf00+288*j,0x8430+512*j,288,0x6d)
    body+=q.s.c.q.wait(wait)+h('cad0fd ab7a a00f00 fa68286b')
    return [(0x5eea24,h('08')),(0x5eea2d,h('e06c2b d0e2 5c00ae6d')),
            (0x6dae00,gate+body),(0x6daf00,mask())]


def edits(image,wait=DELAY):
    guard(image)
    return chunks(wait)


def apply(image,wait=DELAY):
    return verbena.prev.yew.join(image,image,edits(image,wait))


SHA='1d9c6c0329c87eee5a5f7091b1688213afff123dceb7ad4f64d63eb782cb5f8e'
