"""Allow the existing Estoc and Snake Shot rows in the third party position."""
import re
import struct
from contextlib import closing
import sqlite3
from . import lotus_run as t, fennel_rows as f, yew
from .remaster import check

r=t.r
ROOT=r.WORK/'peony'
PARENT=t.SHA
TABLE=0x689900
OLD=0x688800
LOOKUP=0x688700
CODE=0x688600
ROW=struct.Struct('<9H')
TARGETS=(2,4)


def parent():
    b=(t.ROOT/'test.sfc').read_bytes()
    check(r.sha(b)==PARENT,'Wrong Lotus image')
    return b


def guard(b):
    check(r.sha(b[CODE:0x6888ef])=='6bfa5eaf547f506a701ae325c3d24d1ff247f4a8cba67af7f77dd2a710af47a0',
          'Changed throne reader')
    stop=TABLE+0x118
    a,z=TABLE-0x400000,stop-0x400000
    check(r.sha(b[TABLE:stop])=='ea32e17c1dcb91fe6b3b12a3b69bd2a551b12213de06f57272e02cf55f257946'and
          b[TABLE:stop]==b[a:z]==r.rom_bytes()[a:z],'Occupied palace table')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x68))',b,re.S):
        check(not TABLE<=int.from_bytes(m[1],'little')<stop,'Long reference to palace table')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for i in TARGETS:
            src,owner,origin,width,title,slot,length,n=f.META[i]
            pc=0x3d0000+src
            found=db.execute('SELECT category,slot,decoded=archive_ja,archive_en,raw FROM slots WHERE offset=?',(pc,)).fetchall()
            check(found==[('items'if i==2 else 'skills',slot,1,title,b[pc:pc+length])],'Changed Steam row')
            row=ROW.unpack_from(b,OLD+b[LOOKUP+src%256])
            mask=0x680000+row[6]
            check(row[:5]==(src,owner,origin,width,n-1)and row[7]==length and
                  f.mask(title,width,n)==b[mask:mask+n*2],'Changed command tiles')


def edits(b,waits=(1646,1409)):
    guard(b)
    rows=list(ROW.iter_unpack(b[OLD+1:OLD+235]))
    # The lookup contains eight-bit offsets. The final pair shares the
    # same starting index so its second member can be beyond byte 255.
    rows[-2:]=rows[-2:][::-1]
    table=bytearray(1)
    lut=bytearray(256)
    for row in rows:
        src=row[0]
        if not lut[src%256]:
            lut[src%256]=len(table)
        table.extend(ROW.pack(*row))
        if src in (0x410,0x2b8a):
            delay=waits[src==0x2b8a]
            table.extend(ROW.pack(src,0x155b,*row[2:-1],delay))
    table.extend(bytes(4))
    check(len(table)==275 and max(lut)==235,'Invalid command table length')
    code=b[CODE:CODE+187]
    for i in range(0,18,2):
        old=(OLD+i).to_bytes(3,'little')
        check(code.count(old)==1,'Missing table reference')
        code=code.replace(old,(TABLE+i).to_bytes(3,'little'))
    return [(CODE,code),(LOOKUP,bytes(lut)),(TABLE,bytes(table))]


def build(b,**kwargs):
    return yew.join(b,b,edits(b,**kwargs))


SHA='f1d0c168f911d9386fdbefc2ab40cbb002c2760dfcca2672db718e5eb93f4c0e'
FINAL=ROOT/'final'


def record(root=FINAL):
    from concurrent.futures import ThreadPoolExecutor
    base=parent()
    cart=build(base)
    check(r.sha(cart)==SHA,'Unexpected Peony')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as out:
        out.write(cart)
    tape,shots,samples,states=t.victory()
    with ThreadPoolExecutor(4)as pool:
        jobs=[pool.submit(f.capture,root/'khalid'/tag,image)for tag,image in [('control',base),('trial',cart)]]
        jobs.append(pool.submit(t.walk.capture,root/'victory',cart,tape,shots,ram=samples,checkpoints=states))
        jobs.append(pool.submit(t.walk.capture,root/'town',cart,t.t.adjusted(cart),t.t.t.LONG_SHOTS,
                                checkpoints=[11824],ram=t.t.t.LONG_SAMPLES))
        for job in jobs:
            job.result()
