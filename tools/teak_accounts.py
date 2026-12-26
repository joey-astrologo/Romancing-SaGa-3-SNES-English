"""English balance sheet labels in Pidona's acquisition screen."""
from contextlib import closing
import sqlite3
import re
from . import cumin,pomelo as parent,teak_labels as v
from .remaster import check
r,h,w=parent.r,v.h,v.w
ROOT=v.t.ROOT/'accounts'
FIRST,LAST=0x6c1800,0x6c3000
LABELS={950:'Assets',951:'Rank',952:'Capital',953:'Funds',954:'Co.',955:'Next Earnings Forecast'}
DELAYS=(18140,4900,660)
ROWS=((0,48,LABELS[952]),(384,48,LABELS[953]+' /'),(256,64,LABELS[955]))
RANK=LABELS[950]+' / '+LABELS[951]


def ink(x,y,label):
    words={}
    for i,j in v.latin.compose(label,v.batch.FONT)[0]:
        at=v.tile(x+i,y+j)
        bits=(128>>((x+i)&7))<<(8*(at&1))
        words[at&~1]=words.get(at&~1,0)|bits
    return b''.join(b'\xa9'+w(raw)+b'\x0d'+w(0x2000+pos)+b'\x8d'+w(0x2000+pos)
                    for pos,raw in sorted(words.items()))


def delay(n):
    return b'\xa2'+w(n)+h('ca d0 fd')


def jump(pc):
    return b'\x5c'+pc.to_bytes(3,'little')


def build(cart,delays=DELAYS):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        labels=db.execute("select id,en from strings where category='system' and id between 950 and 955")
        check(dict(labels)==LABELS,'Changed Steam labels')
    stock=r.rom_bytes()
    check(cart[FIRST:LAST]==cart[FIRST-4194304:LAST-4194304]==stock[FIRST-4194304:LAST-4194304],'Occupied account space')
    for image in (cart,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6c))',image,re.S):
            check(not FIRST-8<=int.from_bytes(m[1],'little')<LAST+8,'Potential account operand')
    for start,bank,end in v.event_direct.SLOT.iter_unpack(cart[0x410000:0x413c00]):
        check(bank!=0x6c or start>=LAST&65535 or (end or 65536)<=FIRST&65535,'Event overlap')
    code=bytearray()
    edits=[]
    def entry(pc,old):
        check(cart[pc:pc+len(h(old))]==h(old),'Unexpected caller '+hex(pc))
        edits.append((pc,jump(FIRST+len(code))))
    entry(0x6c167e,'a91000a213005cc53ac4')
    code+=b''.join(ink(*row)for row in ROWS)
    code+=delay(delays[0])+h('a91300 8520 a95301 85bf a94000 85c1 a90212 85d0 a9d612 85d2 a21300 9b a24c00 a90100 60')
    entry(0x4c2fc,'a9290120a83a')
    code+=ink(0x480,0,RANK)+delay(delays[1])+h('a9d204 85bf')+jump(0xc4c302)
    entry(0x4c30f,'a9370020a83a')
    code+=jump(0xc4c315)
    check(cart[0x4c349:0x4c34e]==h('a9c50785bf'),'Changed partner count')
    edits.append((0x4c34a,w(0x7ae)))
    entry(0x4c35b,'a93a0020a83a')
    # C4:3D47 advances twelve columns for each of one to three decimal digits.
    for length in (1,2,3):
        x=0x7ae+length*12
        part=ink(x+4,0,LABELS[954])+delay(delays[2])+jump(0xc4c361)
        if length<3:
            code+=h('a5bf c9')+w(x)+h('f00382')+w(len(part))
        code+=part
    check(FIRST+len(code)<=LAST,'Account overflow')
    return v.yew.join(cart,cart,edits+[(FIRST,bytes(code))])


if __name__=='__main__':
    trial=build(parent.read())
    print(r.sha(trial),flush=True)
    v.t.capture(ROOT/r.sha(trial)[:8],trial,script=(ROOT/'status.lua').resolve(),
                extra={'RS_TRADE_SCRIPT':str(r.TEST/'business.lua')})
