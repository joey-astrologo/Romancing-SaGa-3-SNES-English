"""Guarded Yarmouth rows using the existing Peony command layout."""
import sqlite3
from contextlib import closing
from . import narcissus as q, name_entry
from .remaster import check

r,h=q.r,q.h
PARENT='a6e5a6df0aa92571015195c4fe0823ae276929bb73388e936b1e783af932dd23'
SPANS=((0x688100,0x688200,'a2ff644a4db1cd14d5568d1ca6512aac7164d0da7235a6db2e02a95d21fa489d'),
       (0x688210,0x688500,'b57b7cdb2f83566a8b8d2408b25b195bebd75af4673d7f62a731955e3fba8276'),
       (0x68c200,0x68c338,'845b7e30cdb9b22058a3c87ab75637296a39a92f73caba66489174e4b5f76e92'),
       (0x68c340,0x68c580,'b6b5f8920b2dad7b9c0765f70f02a74e56e68f6336cf93f9fa6ed973e31e9808'),
       (0x68c5a0,0x68c780,'82331a3a835afb536616be683e667a19ac63942239c0006c1d5e41e6d83c130d'),
       (0x689560,0x689730,'40745011a6742417b689be210bca2ed9c9a2fe274960e10632bad9383c8703e3'))
ROWS={
    'fleuret':(0x400,0x154c,0x404,4,'Fleuret',48,8,128,0x8360),
    'rapier':(0x408,0x155b,0x404,9,'Rapier',49,8,160,0x9560),
    'feint':(0x2b62,0x155b,0x604,9,'Feint',93,10,160,0x9120),
    'matador':(0x2b9e,0x155b,0x804,9,'Matador',99,10,160,0xc5a0),
    'piercing':(0x2b94,0x155b,0xa04,9,'Piercing Lightning',98,10,288,0xc340),
}
WAITS=(1729,1635,1623,1623,1254)


def guard(b):
    check(b[0x2380f:0x23813]==h('2200415d') and
          r.sha(b[0x5d4100:0x5d417f])=='40797a30c4c82deff5b262fd9801aef5532c034c854c89894f07b384cb986f61' and
          r.sha(b[0x6885fd:0x6886bb])=='a9d190a795689efa633fb5d1e4949cf8215f544b587fe37c546f0b60dec47bb1',
          'Changed underlay')
    for entry in SPANS:
        q.region(b,*entry)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for src,_,_,_,title,slot,length,_,_ in ROWS.values():
            pc=0x3d0000+src
            native=b[pc:pc+length]
            found=db.execute('SELECT category,slot,decoded=archive_ja,archive_en,raw FROM slots WHERE offset=?',(pc,)).fetchall()
            check(found==[('items'if length==8 else 'skills',slot,1,title,native)]and native[0]>0x50,
                  'Changed record '+title)


def edits(b,waits=WAITS):
    guard(b)
    # Four branches reach dispatch in sixteen-bit mode. Earlier misses
    # arrive with A in eight-bit mode instead.
    entry=bytearray(b[0x5d4100:0x5d4177])
    for i in (0x1e,0x2a,0x31,0x5b):
        check(entry[i-1]==0xd0 and entry[i]+i+1==0x77,'Unexpected item miss')
        entry[i]+=25
    # Wrong banks and first-line techniques (including Punch) stay on
    # the exact old path. Only later skill rows or the item tests above
    # can reach the new dispatch.
    for i in (0x0f,0x1e,0x2a,0x31,0x5b):
        entry[i]+=4
    entry.extend(b[0x5d4177:0x5d417b])
    dispatch=name_entry.assemble('oleander')
    check(dispatch[25:30]==h('ea af1bd57e'),'Changed entry')
    code=h('da a5aa 29ff00 aa bf008168 29ff00')+b[0x68862a:0x6886bb]
    for i in range(0,18,2):
        old=(0x689900+i).to_bytes(3,'little')
        check(code.count(old)==1,'Unexpected table')
        code=code.replace(old,(0x688300+i).to_bytes(3,'little'))
    out=[(0x2380f,h('2200c268')),(0x68c200,bytes(entry)+dispatch),(0x688210,code)]
    table=bytearray(1)
    lut=bytearray(256)
    check(len(waits)==len(ROWS),'Missing calibration')
    for row,wait in zip(ROWS.values(),waits):
        src,actor,origin,width,title,_,length,m,offset=row
        check(not lut[src%256]and 0<wait<2048,'Unexpected command')
        lut[src%256]=len(table)
        table+=q.j.p.ROW.pack(src,actor,origin,width,m-1,0x8a30+2*(origin-0x404),offset,length,wait)
        mask=q.j.p.f.mask(title,width,m)
        addr=0x680000+offset
        if offset==0x9120:
            check(mask==b[addr:addr+len(mask)],'Changed Feint')
        else:
            out.append((addr,mask))
    out.extend([(0x688100,bytes(lut)),(0x688300,bytes(table)+bytes(4))])
    check(all(pos==0x2380f or any(a<=pos<pos+len(chunk)<=z for a,z,_ in SPANS)for pos,chunk in out),'Outside guards')
    return sorted(out)


def apply(b,waits=WAITS):
    return q.yew.join(b,b,edits(b,waits))
