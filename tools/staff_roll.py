"""The original staff roll uses 63 rows on 18 cards between battle vignettes."""
from contextlib import closing
from struct import pack,unpack_from
import sqlite3
from . import edelweiss as base,world_map,checkpoint,latin,batch,name_entry,teak_trade
from .remaster import check
r=base.r
ROOT=r.WORK/'staffroll'
# Each tuple names the corresponding Steam records. The SFC repeats some roles.
CREDITS=(
    (722,723),(725,726),(729,(730,731),(733,734)),(737,(738,739),(741,742)),
    (745,(746,747),(749,750),(752,753)),(756,(757,758),(760,761),(760,762),(760,763)),
    (766,(767,768),(770,771),(770,772)),(766,(770,773),(770,774),(770,775)),
    (778,(779,780),(782,783)),(778,(782,784),(782,785)),
    (788,(789,790),(792,793),(795,796)),(799,(800,801),(803,804)),
    (807,(808,809),(811,812),(814,815)),(818,(819,820),(822,823),(822,824)),
    (827,828,829,830,831),(834,835),(838,839,840,841),(849,849,849,851),
)


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        return {i:(ja,en.lstrip('$')) for i,ja,en in db.execute(
            "SELECT id,ja,en FROM strings WHERE category='credits' AND id BETWEEN 722 AND 851 AND en!=''")}


def rows(cart):
    db=source()
    check(r.sha(repr(sorted(db.items())).encode())=='1a8a1720214c95c8126fa579046cfc198208f3d76fbaa2b6abe35c056c0977ea',
          'Changed Steam staff records')
    check(r.sha(cart[0x17ed18:0x17ee0b])=='f21a001567e7ab4390a8e0ba181def47fda6e106a426756c2bddd48bc8a88d37'
          and r.sha(cart[0x3da800:0x3da88c])=='28f28ce2d56e21fe2eccd90b44d5a6d0e5e00fae4bcda2d06d23103686c9b0f4'
          and r.sha(cart[0x3da900:0x3dab74])=='c1d1b4a33b42bd2f59506cfde5d3bb339c3c3e4390dc01119446da9cec519e97',
          'Changed SFC credit rows')
    final=('Production Commander,','Game Design','& Scenario')
    check(' '.join(final)==db[849][1],'Changed final heading')
    k=0
    for page,items in enumerate(CREDITS):
        p=0x170000+unpack_from('<H',cart,0x17ed18+page*2)[0]
        check(cart[p+len(items)]==255,'Staff row count')
        for j,ids in enumerate(items):
            slot=cart[p+j]
            check(slot==k+(6 if k>=53 else 0),'Staff sequence')
            ids=ids if isinstance(ids,tuple)else (ids,)
            def label(i):
                ja,en=db[i]
                return final[j] if i==849 else en if ja.startswith('$') else en.title()
            yield page+1,k,slot,cart[0x17ed8d+2*k],ids,tuple(map(label,ids))
            k+=1
    check(k==63,'Missing staff credits')


def cards(cart):
    lines=list(rows(cart))
    for page in range(1,19):
        group=[row for row in lines if row[0]==page]
        pairs=[labels for *_,labels in group if len(labels)==2]
        if pairs:
            a,b=[max(batch.width(text) for text in col)for col in zip(*pairs)]
            start=(256-a-b-12)//2
        total=0
        for _,k,slot,y,ids,labels in group:
            if len(labels)==2:
                runs=[(start,labels[0]),(start+a+12,labels[1])]
            else:
                runs=[((256-batch.width(labels[0]))//2,labels[0])]
            ink={(x+dx,v) for dx,s in runs for x,v in latin.compose(s,batch.FONT)[0]}
            left=min(x for x,v in ink)//8
            n=(max(x for x,v in ink)-8*left)//16+1
            if left+2*n>32:
                left=32-2*n
            check(0<=left and all(8<=x<248 and 0<=v<=15 for x,v in ink),'Staff width')
            data=bytearray(32*n)
            for x,v in ink:
                x-=8*left
                data[32*(x//16)+16*(v//8)+8*(x//8%2)+v%8]|=128>>(x%8)
            total+=n
            check(total<=63,'Staff VRAM')
            yield page,k,slot,y,ids,runs,ink,left,bytes(data)


def changes(cart):
    check(r.sha(cart)==base.SHA and r.sha(cart[0x2bed0e:0x2beeed])=='eba1c6bcded80d7cd7874f3697de486d440931b465ae837aec82780f8dd79eb0',
          'Staff parent or reader')
    stock=r.rom_bytes()
    used=[(0x300,0x780)]
    for pos,data in world_map.layout(world_map.base.read()).items():
        if pos>=0x790780:
            used.append((pos-0x790000,pos-0x790000+len(data)))
    free=checkpoint.mirror_gaps(stock,cart,0x79,0x780,0x880,reserved=used)
    directory=bytearray()
    parts={}
    for page,k,slot,y,ids,runs,ink,left,data in cards(cart):
        addr=checkpoint.fit(free,len(data))
        parts[0x790000+addr]=data
        directory.extend(pack('<HBB',addr,left,len(data)//32))
    parts[0x790780]=directory
    code=name_entry.assemble('staff_roll')
    check(len(code)<=0x39,'Staff code length')
    parts[0x2bed47]=code
    parts[0x2bed83]=b'\xea'*3
    parts[0x2bedbd]=b'\x10'
    parts[0x2bee18]=bytes.fromhex('bf000079')
    return [(p,cart[p:p+len(data)],data)for p,data in parts.items()]


def trial():
    parent=base.read()
    return checkpoint.compose(parent,base.SHA,changes(parent))


def folder(cart):
    return ROOT/r.sha(cart)[:8]


def capture(cart):
    teak_trade.capture(folder(cart),cart,script='staff_roll.lua')
