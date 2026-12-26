"""Staff and Sunshine rows for the palace fight, using the checked Peony draw."""
from contextlib import closing
import re
import sqlite3
import struct
from . import iris_pilot as pilot, peony as p, yew
from .remaster import check

r,h=pilot.r,bytes.fromhex
ROOT=r.WORK/'jasmine'
PARENT=pilot.SHA
# source, origin, width in cells, exact Steam text, slot, native bytes, bytes per strip
ROWS={
    'staff':(0x03f0,0x0404,9,'Staff of Vivacity',46,8,208),
    'crush':(0x2aa4,0x0604,9,'Crushing Blow',74,10,192),
    'heal':(0x2b12,0x0804,9,'Power Heal',85,10,192),
    'strike':(0x2b58,0x0a04,9,'Staff Strike',92,10,272),
    'sun':(0x2f7c,0x0404,6,'Sunshine',198,10,192),
}
OWNERS=(0x155b,0x154c)
MASKS=(0x7600,0x77a0,0x7920,0x7c00,0x7e20)
WAITS=(1507,1496,1539,1530,1539,1530,1310,1300,1544,1534)
AREAS=((0x6885fd,0x688600,'7ee18ec8711b80485879cf3735fbe173a1a69e7e57c96882f61d9df85f0c8558'),
       (0x687000,0x687200,'d2e7b1629fc3ff1e075706d2dc0fa84669c90e8f0172be944c5ecd91539a0bbf'),
       (0x687300,0x687600,'b4e6186bc7e354612cd11d4124a6bee926dc8be04f57c13835d117d9f1e4dfb5'),
       (0x687600,0x687b40,'320ca91a3d74e22cd1f43511ba922b316e1f7ef1c3f466593ba5f183ead99b12'),
       (0x687c00,0x687fc0,'58d128e825666999db8b7dd99ec56cb1dee331f72fb3ca57326ea91182936b10'))


def guard(b):
    stock=r.rom_bytes()
    for i,j,sha in AREAS:
        check(b[i:j]==b[i-0x400000:j-0x400000]==stock[i-0x400000:j-0x400000]and r.sha(b[i:j])==sha,
              'Occupied palace extension')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x68))',b,re.S):
        check(not any(i<=int.from_bytes(m[1],'little')<j for i,j,_ in AREAS),'Existing reference')
    for pos in range(0x410000,0x413c00,5):
        start=int.from_bytes(b[pos:pos+3],'little')
        end=start+int.from_bytes(b[pos+3:pos+5],'little')
        check(not any(i<end and start<j for i,j,_ in AREAS),'Existing event')
    check(r.sha(b[0x688600:0x6886bb])=='23ccb98b2fb17875d372dae8072b43e682ca5062d1b0b0f8bc71f2c2d19f1d07'and
          r.sha(b[0x688700:0x688800])=='0bd72436a241f98251dda40312613b59e5ee2ef6c6929b35d580581ee42536a0'and
          r.sha(b[0x689900:0x689a13])=='6b0c5d807007a1a794f895d151ed34b0c4693e5ae02b5aeda4d73dd3df43742b',
          'Changed command lookup')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for src,_,_,title,slot,size,_ in ROWS.values():
            pc=0x3d0000+src
            native=b[pc:pc+size]
            found=db.execute('SELECT category,slot,decoded=archive_ja,archive_en,raw FROM slots WHERE offset=?',(pc,)).fetchall()
            check(found==[('items'if size==8 else 'skills',slot,1,title,native)]and (native[0]<0x50)==(size==8),
                  'Changed record '+title)


def recipe(b,waits=WAITS):
    # Replace only the padded palace lookup. The ASL takes one NOP.
    # BRA +0 pays the difference between AND #255 and an untaken BMI.
    lookup=h('ea'*6+'8000 da a5aa 29ff00 0a aa bf007068 30d3')
    check(len(lookup)==22 and b[0x68862a:0x68862c]==h('d00f'),'Changed branch')
    out=[(0x688614,lookup),(0x6885fd,h('4c0073'))]
    table=bytearray(1)
    index=list(b[p.LOOKUP:p.LOOKUP+256])
    for i,(src,origin,width,text,slot,size,n)in enumerate(ROWS.values()):
        check(not index[src%256],'Overlapping low byte')
        index[src%256]=0x8000+len(table)
        for j,owner in enumerate(OWNERS):
            delay=waits[i]if len(waits)==5 else waits[i*2+j]
            table+=p.ROW.pack(src,owner,origin,width,n-1,0x8a30+2*(origin-0x404),MASKS[i],size,delay)
        out.append((0x680000+MASKS[i],p.f.mask(text,width,n)))
    code=b[0x68862c:0x6886bb]
    for j in range(0,18,2):
        x=(0x689900+j).to_bytes(3,'little')
        check(code.count(x)==1,'Changed row reader')
        code=code.replace(x,(0x687500+j).to_bytes(3,'little'))
    double=code.replace(h('e6aa'),h('e6aae6aa')).replace(h('c6aa'),h('c6aac6aa'))
    check(len(double)==len(code)+4,'Unexpected staff reader')
    out.extend([(0x687000,struct.pack('<256H',*index)),(0x687500,bytes(table)+bytes(4)),
                (0x687300,h('29ff00 c92500 b003 4c3b74 4c3b73')),(0x68732c,code),(0x68742c,double)])
    return sorted(out)


SHA='f27ae2d49ba4774c54b31b5519ae8158643715807574cdac932eeb75539907fe'


def edits(b):
    guard(b)
    return recipe(b)


def apply(b):
    cart=yew.join(b,b,edits(b))
    if r.sha(b)==PARENT:
        check(r.sha(cart)==SHA,'Changed initial Jasmine rows')
    return cart
