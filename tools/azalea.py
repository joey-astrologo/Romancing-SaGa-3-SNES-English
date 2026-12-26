"""Evil Ogre’s last attacker and the staged reply in the blue battle window."""
from contextlib import closing
import re
import sqlite3
from . import latin, orchid as q, name_entry as e, batch, cartridge, yew, sorrel_target_survey as survey
from .remaster import check

r,t,h=q.r,q.t,bytes.fromhex
ROOT=r.WORK/'azalea'
FINAL=ROOT/'paired'
PARENT=q.SHA
NAMES=('Julian','Ellen','Sarah','Thomas','Khalid','Mikhail','Monika','Katarina')
LINE='is way too strong...'
STEPS=(2,4,6,0,8,10,12,14,17,18,20)
START=0x62e100
END=0x62e900
SLOTS=(0xae00,0xb040,0xb280,0xc400,0xc640,0xc880,0xcac0,0xd200,0xd440,0xd680)
AREAS=[(START,END)]+[(0x620000+s,0x620240+s)for s in SLOTS]


def mask(n):
    ink,_=latin.compose(LINE[:n],batch.FONT)
    outline={(x+a,y+b)for x,y in ink for a,b in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    buf=bytearray(h('005500aa')*144)
    for x,y in ink|outline:
        pos=288*(y//8)+16*(x//8)+2*(y%8)
        bit=128>>(x%8)
        buf[pos]|=bit
        if (x,y)in ink:
            buf[pos+1]&=~bit
        else:
            buf[pos+1]|=bit
    return bytes(buf)


def parent():
    cart=(q.FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==PARENT,'Wrong Orchid')
    return cart


def guard(cart):
    stock=r.rom_bytes()
    check(cart[START:END]==cart[START-0x400000:END-0x400000]==stock[START-0x400000:END-0x400000]and
          r.sha(cart[START:END])=='e52e71795c8bda6b075a005c23ed50504a81454c5439227f036d8ff84d1f0a29','Occupied name area')
    for a,z in AREAS:
        check(cart[a:z]==cart[a-0x400000:z-0x400000]==stock[a-0x400000:z-0x400000],'Occupied strip')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x62))',cart,re.S):
        check(not any(a<=int.from_bytes(m[1],'little')<z for a,z in AREAS),'Existing long reference')
    check(r.sha(cart[0x3eb6a5:0x3eb839])=='14507c7ebf0edea0e781f6ab1472dcda15a0625f3478024dec13c391cae4007a' and
          r.sha(cart[0x2d180:0x2d1ff])=='0fa056f85eea91678da47629a7f89afb08c3cda0882796ac6cef6c02b2e25f2e' and
          cart[0x3d9864:0x3d9866]==h('3c01') and cart[0x3d9b3c:0x3d9b4b]==h('27253c24ececec221c78dd5cececec'),
          'Changed battle window')
    for pc,expected in ((cartridge.FINAL_WIDTHS,batch.WIDTHS),(cartridge.TRIAL_MASKS,batch.MASKS)):
        check(cart[pc:pc+len(expected)]==expected,'Changed Bold')
    check(all(cart[0x52d00+e.CODES[c]]==batch.CODES[c]for c in e.UPPER+e.LOWER),'Changed keyboard')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        check(db.execute("select ja,en from strings where category='final_battle' and id=1").fetchone()==
              survey.LINE==('{LAST_ATTACKER_PC}\n・・・恐るべし・・・','{LAST_ATTACKER_PC}\n'+LINE),'Wrong last words')
        for i,name in enumerate(NAMES):
            pc=0x3d1480+8*i
            row=db.execute("select offset,raw,decoded,archive_ja,archive_en from slots where category='characters' and slot=?",(i,)).fetchone()
            check(row[:2]==(pc,cart[pc:pc+8]) and row[2]==row[3] and row[4]==name,'Wrong name slot')


def steps(cart,i):
    n=len(cart[0x3d1480+8*i:0x3d1488+8*i].rstrip(b'P'))
    return bytes((j*len(NAMES[i])+n-1)//n for j in range(1,n+1)).ljust(8,b'\0')


def edits(cart):
    guard(cart)
    reader=e.assemble('azalea')
    half=e.assemble('battle_names')[0x1a5:]
    check(len(reader)<=768 and len(half)<=128 and half==cart[0x3ff9a5:0x3ff9a5+len(half)]and
          half.startswith(h('bf00d0ed'))and half.endswith(b'\x60'),'Wrong letter renderer')
    names=''.join(s.ljust(8)for s in NAMES)
    slots=iter(SLOTS)
    pointers=[next(slots)if n else 0 for n in STEPS]
    strips=[(0x620000+s,mask(n))for s,n in zip(pointers,STEPS)if n]
    return strips+[(0x3eb6f8,h('2200e162')),(START,reader),(0x62e400,half),(0x62e480,b''.join(s.to_bytes(2,'little')for s in pointers)),
            (0x62e4c0,b''.join(steps(cart,i)for i in range(8))),
            (0x62e500,bytes(batch.CODES[c]for c in names)),(0x62e570,h('fc85fc86')*4+h('005500aa')*68)]


def build(cart):
    return yew.join(cart,cart,edits(cart))

