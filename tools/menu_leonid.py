"""Leonid's four innate skills in the red equipped list."""
from contextlib import closing
import re
import sqlite3
from . import celandine as base, checkpoint, hemlock_aliases, name_entry, redwood_formations, shop_prompts
from .remaster import check

r=base.r
ROOT=r.WORK/'menu-leonid'
NAMES=('Suck Blood','Gaze','Rise of the Damned','Caress')


def changes(cart):
    stock=r.rom_bytes()
    check(cart[0x3e079b:0x3e079f]==cart[0x3e38d2:0x3e38d6]==bytes(range(212,216)),
          'Changed Leonid skills')
    check(cart[0x65a100:0x65ac00]==stock[0x25a100:0x25ac00],'Changed Leonid mirror')
    for image in (stock,cart):
        check(not any(0xa0f8<=int.from_bytes(m[1],'little')<0xac08 for m in
                      re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..)\x65)',image,re.S)),
              'Occupied Leonid mirror')
    masks=bytearray(2560)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        for i,title in enumerate(NAMES):
            n=212+i
            pc=0x3d27c0+n*10
            raw,jp,steam=db.execute("SELECT raw,decoded,archive_ja FROM slots WHERE category='skills' AND slot=?",
                                    (n,)).fetchone()
            check(cart[pc:pc+10]==raw and jp==steam and cart[0x3e94c3+n]==255,'Wrong Leonid source')
            checkpoint.text_rows(db,'skills',n+1,[title],160,1)
            masks[i*640:i*640+640:2]=shop_prompts.cell_data(title,10,0)
    code=name_entry.assemble('menu_leonid')
    check(len(code)<=256 and cart[0x2bf3_3d:0x2bf3_43]==bytes.fromhex('ab7afa28186b'),
          'Unexpected spell fallback')
    return [(0x2bf318,bytes.fromhex('c9996c9020'),bytes.fromhex('5c00a165ea')),
            (0x65a100,cart[0x65a100:0x65a100+len(code)],code),(0x65a200,cart[0x65a200:0x65ac00],bytes(masks))]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def capture(c):
    hemlock_aliases.capture(ROOT/r.sha(c)[:8],c,redwood_formations.seeds()['six'],driver='menu_leonid.lua')
