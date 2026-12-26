"""Isolated Bold rendering of Steam system 1310 using the current hero."""
from contextlib import closing
import re
import sqlite3
from . import teak_labels as v, name_entry as n,party_names as actors
from .remaster import check
r,h=v.r,v.h
START,END=0x6cab00,0x6cb680
CHARS={**n.CODES,',':0x6c,'?':0x6d}
BEFORE,AFTER='President ',', what would you like to do?'


def question(name):
    return BEFORE+name+AFTER


def build(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select en from strings where category='system' and id=1310").fetchall()
        check(rows==[(question('{HERO}'),)],'Changed president prompt')
    check(cart[0x529a0:0x529e0]==b''.join(n.encode(s.ljust(8))for s in actors.NAMES),'Changed default names')
    check(cart[0x4c2c9:0x4c2d8]==h('a900f3 a27e08 20fb39 a92501 20a83a'),'Changed prompt')
    stock=r.rom_bytes()
    check(cart[START:END]==stock[START-4194304:END-4194304],'Occupied prompt span')
    for image in (cart,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6c))',image,re.S):
            check(not START-8<=int.from_bytes(m[1],'little')<END+8,'Prompt operand')
    code=n.assemble('teak_president')
    check(len(code)<1024 and len(BEFORE)==10 and len(AFTER)==28,'Prompt size')
    widths,ids,glyphs=bytearray(256),bytearray(256),bytearray(len(CHARS)*16)
    for i,(char,index)in enumerate(CHARS.items()):
        pixels,advance=v.latin.letter(char,v.batch.FONT)
        check(advance<=9,'Wide glyph')
        ids[index]=i
        widths[index]=advance
        for x,y in pixels:
            glyphs[i*16+y]|=128>>x
    parts=[(0x4c2c9,h('5c00ab6c')),(START,code),(0x6caf00,ids),(0x6cb100,glyphs),
           (0x6cb500,widths),(0x6cb620,n.encode(BEFORE)),(0x6cb640,bytes(CHARS[c]for c in AFTER))]
    return v.yew.join(cart,cart,[(addr,bytes(data))for addr,data in parts])


def capture(folder,cart,name=None):
    script=(r.TEST/'business.lua').read_text()
    if name is not None:
        raw=name if isinstance(name,bytes)else n.encode(name.ljust(8))
        check(len(raw)==8,"Wrong name field")
        script=script.replace('    entry("trade",',''.join(f'    write({0xf300+i},{c})\n'for i,c in enumerate(raw))+'    entry("trade",')
    script=script.replace('if name == "raised" then','if name == "board" then')
    src=folder.with_suffix('.lua')
    src.parent.mkdir(parents=True,exist_ok=True)
    with src.open('x')as out:out.write(script)
    v.t.capture(folder,cart,script='teak_trade.lua',extra={'RS_TRADE_SCRIPT':str(src.resolve())})


if __name__=='__main__':
    a=build(v.build(v.base.read()))
    print(r.sha(a),flush=True)
    capture(v.t.ROOT/'question'/r.sha(a)[:8]/'julian',a)
