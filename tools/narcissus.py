"""Restore the previous command rows after Defend on the palace routes."""
import re
import struct
import sqlite3
from contextlib import closing
from . import jasmine_cancel as prior, yew
from .remaster import check

j=prior.j
h,r=j.h,j.r
PARENT=prior.SHA
SHA="4da3032a0ede773be9ce328d4a25c13cfc523274b0f78db475db9d8da58fb882"
ROOT=r.WORK/'narcissus'
REGIONS=((0x686b00,0x686d00,'de710288440954aa4c1b66789e71a6675fa52ca55355282293080dbb1322c472'),
         (0x689a20,0x689b20,'a031fda49505bda7396517919e7b2647a7b3a853f48a03b5d318eaf8ebd9a8f7'))
SOURCE=0x687200
# Earlier placements of Masquerade and Lightspeed share names with other
# records. Match both the table entries and their actual mask sources.
ROWS=(2,3,4,5,6,7,8,9,10,11,12)


def parent():
    b=(j.ROOT/'final/test.sfc').read_bytes()
    check(r.sha(b)==PARENT,'Expected Jasmine')
    return b


def region(b,lo,hi,digest):
    check(r.sha(b[lo:hi])==digest and
          b[lo:hi]==b[lo-0x400000:hi-0x400000]==r.rom_bytes()[lo-0x400000:hi-0x400000],
          'Occupied command mirror')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x68))',b,re.S):
        check(not lo<=int.from_bytes(m[1],'little')<hi,'Existing reference')
    for pos in range(0x410000,0x413c00,5):
        pc=int.from_bytes(b[pos:pos+3],'little')
        end=pc+int.from_bytes(b[pos+3:pos+5],'little')
        check(not(lo<end and pc<hi),'Event overlap')


def guard(b):
    for row in REGIONS:
        region(b,*row)
    check(r.sha(b[0x688700:0x688800])=='0bd72436a241f98251dda40312613b59e5ee2ef6c6929b35d580581ee42536a0'and
          r.sha(b[0x6a9140:0x6a9170])=='64b484f5578f55cae44cc19dcb937ac170853e6ebc40fb5b09d6ea7e712f2034'and
          r.sha(b[SOURCE:SOURCE+190])=='4a0c21c07078396ce97c05c17557e4182396f84e06973cc1bb90f6600b180aca'and
          r.sha(b[0x689900:0x689a13])=='6b0c5d807007a1a794f895d151ed34b0c4693e5ae02b5aeda4d73dd3df43742b',
          'Changed dispatch')
    expected=dict(j.recipe(b))
    for pos in (0x687000,0x687500):
        check(b[pos:pos+len(expected[pos])]==expected[pos],'Changed Jasmine records')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for i in ROWS:
            src,_,_,width,title,slot,length,n=j.p.f.META[i]
            pc=0x3d0000+src
            native=b[pc:pc+length]
            found=db.execute('SELECT category,slot,decoded=archive_ja,archive_en,raw FROM slots WHERE offset=?',(pc,)).fetchall()
            check(found==[('items'if length==8 else 'skills',slot,1,title,native)]and native[0]>0x50,
                  'Changed record '+title)
            entry=j.p.ROW.unpack_from(b,0x689900+b[0x688700+src%256])
            at=0x680000+entry[6]
            check(entry[0]==src and entry[4]==n-1 and b[at:at+2*n]==j.p.f.mask(title,width,n),
                  'Changed original tiles')


# DEX / BNE costs 38 master clocks per iteration in this bank.
DELAYS=(31,47,28,28,31,30,38,31,30,37,34,30,40)


def edits(b,delays=DELAYS):
    guard(b)
    index=list(struct.unpack_from('<256H',b,0x687000))
    index=[i if i>=0x8000 else 0 for i in index]
    records=bytearray()
    rows=[row for row in j.p.ROW.iter_unpack(b[0x689901:0x689a0f])if row[1]!=0x153d]
    check(len(delays)==len(rows)==13,'Unexpected row count')
    for row,adjust in zip(rows,delays):
        k=row[0]&255
        if not index[k]:
            index[k]=0x2520+len(records)
        check(index[k]<0x8000 and 0<row[-1]-adjust<2048,'Changed timing')
        records.extend(j.p.ROW.pack(*row[:-1],row[-1]-adjust))
    records.extend(bytes(4))
    check(b[SOURCE+8:SOURCE+17]==h('bf007068 1017 29ff00'),'Changed lookup')
    # Existing staff records stay at 68:7500. A positive offset selects
    # a row at 68:9A20. BNE at 724A now tries another record of the
    # same skill, so Moulin Rouge works in either command position.
    return [(0x686b00,struct.pack('<256H',*index)),(SOURCE+8,h('bf006b68 f017 29ff7f')),
            (SOURCE+0x4b,h('f0')),(0x689a20,bytes(records))]


def apply(b):
    image=yew.join(b,b,edits(b))
    if r.sha(b)==PARENT:
        check(r.sha(image)==SHA,'Wrong Narcissus image')
    return image


def combined(b):
    origin=prior.apply(b)
    delta=edits(origin)
    trial=yew.join(origin,origin,delta)
    spans=prior.combined(b)+[x for x in delta if not SOURCE<=x[0]<SOURCE+190]
    return sorted((p,trial[p:p+len(data)])for p,data in spans)
