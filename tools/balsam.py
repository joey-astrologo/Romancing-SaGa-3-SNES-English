"""Broadsword in the seven-cell weapon row on top of Campanula."""
from contextlib import closing
import re
import sqlite3

from . import campanula as c, campanula_check, battle_cedar, yew
from .remaster import check

r,h=c.r,bytes.fromhex
ROOT=r.WORK/'balsam'
PARENT=campanula_check.SHA
PRIOR=((0x68c200,0xac,'06b8ebcb7218cc48055b0e781b51247efc98ffb4f08bef9dbb5697b5a841012a'),
       (0x687100,0xb8,'ef5d3a101d271885696d0d5143e9fc88d96c1743bad30530ea6d6e60baa4c6c2'),
       (0x6871f8,45,'e5e9cb426c5c8f08eb75736ca27645ec90e5f24d043ee645959e35f34663665f'),
       (0x2a0ee0,0xa0,'26d5f4a5dde7bbbcdbae3e31f6b925612ff93a776907497524ed23690bc6e10a'))
SPARE=((0xed6340,0xed6380),(0x68d900,0x68dc00))


def parent():
    data=(campanula_check.ROOT/'test.sfc').read_bytes()
    check(r.sha(data)==PARENT,'Expected ordered command reader')
    return data


def guard(data):
    stock=r.rom_bytes()
    for addr,size,digest in PRIOR:
        check(r.sha(data[addr:addr+size])==digest,'Changed command entry '+hex(addr))
    check(data[0x68d900:0x68dc00]==data[0x28d900:0x28dc00]==stock[0x28d900:0x28dc00]and
          r.sha(data[0x68d900:0x68dc00])=='42ceb5d1ebd050c5c8a0301e1ddba240c99d9779572b497eb5b03f0b58c65f32',
          'Occupied weapon mirror')
    check(data[0x2d6340:0x2d6380]==stock[0x2d6340:0x2d6380]==b'\xff'*64,'Occupied width padding')
    check(data[0x686c90:0x686c92]==h('7a25')and data[0x688190:0x688192]==h('7f00')
          and data[0x6870c8]==0,'Changed C8 alias lookup')
    for slot,bank,end in c.d.a.f.event_direct.SLOT.iter_unpack(data[0x410000:0x413c00]):
        check(not any((bank<<16|slot)<b and (bank<<16)+(end or 65536)>a for a,b in SPARE),'Event overlap')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x68\xed]))',data,re.S):
        check(not any(a<=int.from_bytes(match[1],'little')<b for a,b in SPARE),'Existing reader')
    for ptr in (0xed6340,0x68d900,0x68d90f,0x68d950,0x68d9a0,0x68da00,0x68dae0,0x68711f,0x68c2a8):
        check(ptr.to_bytes(3,'little')not in data,'Unexpected pointer '+hex(ptr))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("SELECT category,slot,decoded,archive_ja,archive_en,raw FROM slots WHERE offset=?",
                        (0x3d02c8,)).fetchall()
    check(rows==[('items',9,'ブロードソード','ブロードソード','Broadsword',data[0x3d02c8:0x3d02d0])]
          and data[0x3d02c8:0x3d02d0]==h('dcace5d990e5d950'),'Changed item 9')


def renderer(restore):
    # Keep the original scratch registers and X exit. The first katakana
    # is a single byte. Pay for the two transfers by skipping that glyph.
    delay=h('8000 a29b05')if restore else h('eaeaea 8000 a2cc05')
    raw=h('da')+delay+h('cad0fd e220 e6aa e67ee67e 22daaafe c67ec67e e664 c6aa c230485a8b')
    for i in (0,1):
        raw+=c.x.transfer(0xda00+i*224,0x8a30+i*512,224,0x68)
    return raw+h('8000')*(5 if restore else 1)+h('ab7a68fa83016828a6aa6b')


def edits(data):
    guard(data)
    # C2A8 already has first row, FD and 8 bytes. Copy the entire width
    # fallback, with the original short-branch destinations still local.
    dispatch=h('d01a a5aa c9c802 f00f 2480 c90803 f004 5cfc0eea 5c220fea 5c00d968')
    dispatch+=data[0x2a0f66:0x2a0f7f]
    origin=h('a57e c90404 f004 5c550fea 4c50d9')
    # Restore only after the palace and square handlers have missed.
    # The low-byte C8 slot is shared with Moulin Rouge in the palace.
    restore=h('ad1bd5 c93c0b f02d a5aa c9c802 d026 a57e c90404 d01f a580 c90700 d018 '
              'e220 a52a d012 a54b c908 d00c a5ac c9fd d006 c220 fa 4ca0d9 c220 fa68285cdaaafe')
    pieces=[(0x2d6340,dispatch),(0x68711f,h('4c0fd9')),(0x68c2a8,h('5c4063ed')),
            (0x68d900,origin),(0x68d90f,restore),(0x68d950,renderer(False)),(0x68d9a0,renderer(True)),
            (0x68da00,battle_cedar.panel('Broadsword'))]
    check(len(dispatch)<=64 and len(pieces[-1][1])==448 and
          all(a+len(raw)<=b for (a,raw),(b,_)in zip(pieces,pieces[1:])),'Overlapping command code')
    return pieces


def apply(data):
    return yew.join(data,data,edits(data))
