"""Whole dialogue runs in town events. Keep the original conditions and state writes."""
from contextlib import closing
from functools import lru_cache
import json
import sqlite3

from . import (starflower as base, batch, checkpoint, event_direct, field_blocks,
               sfc, windows)
from .remaster import check

r = base.r
ROOT = r.WORK/'residents'/'verified'
# SFC event -> Steam line, exact command prefix / suffix around the text.
SOURCES = {
    0x003:(42333,'3386ef0002/'),    0x004:(42342,'3386ef0002/'),    0x005:(42349,'3386ef0002/'),
    0x006:(42356,'3386ef0002/'),    0x008:(42375,'4d3386ef0002/'),    0x00D:(42448,'4d/'),
    0x010:(42514,'4d/'),    0x016:(42689,'4d/'),    0x04D:(74696,'351a81/35bb84'),
    0x04E:(74710,'351a81/'),    0x050:(74769,'351a814d/'),    0x069:(75830,'/'),
    0x075:(68229,'4d/'),    0x079:(68274,'4d/'),    0x07A:(68285,'4d/'),
    0x09D:(71205,'4d/'),    0x0A0:(71244,'/'),    0x0A1:(71253,'/'),
    0x0B8:(41215,'34bb0800be/'),    0x0B9:(41229,'34bb0808af4d/'),    0x0BA:(41240,'34bb0800c0/368903'),
    0x0C6:(28745,'4d/'),    0x0C7:(28752,'/'),    0x0C8:(28762,'33a42f00ca/'),
    0x0C9:(28773,'/'),    0x0CA:(28786,'/351e82'),    0x0E9:(29932,'4d/'),
    0x0EA:(29937,'4d/'),    0x0EB:(29946,'4d/'),    0x0EC:(29953,'/'),
    0x0ED:(29962,'4d/'),    0x0EE:(29971,'4d/351e81'),    0x0EF:(29985,'334e0000f3/'),
    0x0F2:(30169,'4d/'),    0x41F:(51117,'4d/'),    0x42B:(51757,'/'),
    0x42C:(51760,'/'),    0x42E:(51789,'4d/'),    0x4E4:(46182,'/'),
    0x598:(80913,'4d/350c81'),    0x599:(80923,'/'),    0x59A:(80932,'4d/'),
    0x59B:(80939,'/'),    0x5B1:(81483,'4d/'),    0x5C6:(82343,'4d/'),
    0x5C7:(82354,'4d/'),    0x5D9:(76639,'/'),    0x5DA:(76645,'/'),
    0x5E6:(77235,'/'),    0x65C:(57334,'/'),    0x661:(57554,'34bb0106634d/'),
    0x662:(57562,'34bb0206634d/'),    0x669:(57717,'/'),    0x66A:(57735,'34d9020ace/'),
    0x66C:(57758,'/'),    0x66D:(57767,'/'),    0x66E:(57774,'/'),
    0x66F:(57785,'4d/'),    0x674:(38228,'/'),    0x675:(38237,'/'),
    0x677:(38258,'4d/'),    0x6A1:(41606,'/351282'),    0x6A2:(41615,'4d/351282'),
    0x6B0:(41892,'/'),    0x6B1:(41901,'4d338a0c06b2/'),    0x6B2:(41908,'/'),
    0x6F2:(39814,'4d/'),    0x6F3:(39818,'/'),    0x6F4:(39828,'4d/'),
    0x6F5:(39832,'4d/'),    0x760:(14738,'4d/'),    0x761:(14742,'/350e82'),
    0x8AA:(70587,'/'),    0x904:(18703,'4d/'),    0x905:(18711,'4d/'),
    0x97D:(68685,'/'),    0x97E:(68694,'4d/'),    0x980:(68712,'4d/'),
    0x981:(68722,'4f1602/'),    0x982:(68732,'/'),    0x983:(68741,'4d/350c82'),
    0x987:(68839,'4d/'),    0x98B:(69019,'/'),    0x994:(69222,'/'),
    0xA06:(31251,'4d/'),    0xA07:(31261,'4d/'),
}
LINES = {k:v[0] for k,v in SOURCES.items()}
# Callers that set a small speech window before the destination. Limit replies
# in shared menu exits to the narrow window too, independently of the direction.
NARROW = {0x42B,0x42C,0x5D9,0x5DA,0x65C,0x6B2}
# Additional glyph readings checked in the Japanese sentences in this group.
GLYPHS = {0x2267:'ぱ',0x214e:'隠',0x23c0:'滝',0x2200:'封',0x221a:'起',0x2315:'迷',
          0x23ec:'呪',0x2385:'坊',0x213d:'説',0x237f:'縦',0x2326:'帯',0x237c:'鎖',
          0x228e:'四',0x23af:'病',0x2239:'的',0x2222:'番',0x21d2:'直',0x23ea:'孫',
          0x234b:'建',0x216b:'親',0x2296:'越'}
NEXT = bytes.fromhex('2c4f40')


def japanese(text):
    # The kana pairs share shapes here. The cartridge also uses a long vowel
    # stroke for 一. The island uses 竜 where the port spells the same word 龍.
    return ''.join(text.split()).replace('⏸','').translate(str.maketrans('ヘベペー龍','へべぺ一竜'))


def pages(text,width,height,*,min_pages=1):
    """Retain Steam pauses, add manual pages as needed, balance the lines per page."""
    parts = [p.split() for p in text.split('⏸') if p.strip()]
    check(parts and all(c in batch.FONT for p in parts for word in p for c in word),'Field alphabet')
    result = []
    for words in parts:
        # Keep the last block free. A full bottom row would scroll immediately.
        limit = (width-1)*16
        @lru_cache(None)
        def wrap(i):
            if i==len(words):
                return 0,0,()
            choices = []
            for j in range(i+1,len(words)+1):
                line = ' '.join(words[i:j])
                slack = limit-batch.width(line)
                if slack<0:
                    break
                n,cost,tail = wrap(j)
                choices.append((1+n,cost+slack**2,(line,*tail)))
            check(choices,'Word too wide '+words[i])
            return min(choices)
        count,_,lines = wrap(0)
        blocks = (count+height-1)//height
        if len(parts)==1:
            blocks = max(blocks,min_pages)
        for k in range(blocks):
            end = (len(lines)+blocks-k-1)//(blocks-k)
            check(0<end<=height,'Empty or overflowing page')
            result.append(lines[:end])
            lines = lines[end:]
    check(len(result)>=min_pages,'Lost native pause')
    check(' '.join(row for p in result for row in p)==' '.join(text.replace('⏸',' ').split()),'Changed English')
    return tuple(result)


def source(cart):
    check(r.sha(cart)==base.SHA,'Residents parent')
    rom = r.rom_bytes()
    bounds = list(sfc.event_ranges(rom))
    check(len(set(LINES.values()))==len(SOURCES),'Duplicate Steam record')
    # Both gates say exactly the same thing in Japanese. The original
    # north gate shares its actor list with Undine’s students (66F).
    for pos,n in [(0x3860f5,0x661),(0x3860ff,0x66f),(0x386171,0x662)]:
        check(cart[pos:pos+2]==rom[pos:pos+2]==n.to_bytes(2,'little'),'Moses actors')
    rows = {}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs = {int(k,16):c for k,c in db.execute('select code,glyph from glyphs')}
        check(all(glyphs.get(k,c)==c for k,c in GLYPHS.items()),'Conflicting reading')
        glyphs.update(GLYPHS)
        for i,(line,spec) in SOURCES.items():
            label,ja,en,raw = db.execute('select label,ja,en,en_cells from messages where line=?',(line,)).fetchone()
            if i in (0x661,0x662):
                check(label==('mosesng' if i==0x661 else 'mosessg'),'Moses gate')
            check(all(t in sfc.CONTROL for t in sfc.symbols(json.loads(raw)) if t.startswith('*')),'Live directive')
            pre,post = map(bytes.fromhex,spec.split('/'))
            event,_,lo,hi = bounds[i]
            data = rom[lo:hi]
            check(i==event and cart[lo:hi]==data and data.startswith(pre) and data.endswith(post),
                  f'Changed Japanese event {i:03X}')
            text = data[len(pre):len(data)-len(post)]
            # Decode on glyph boundaries. Low bytes 24 and 2C can also occur inside kanji.
            pos,pauses,letters = 0,0,[]
            while pos<len(text):
                op = text[pos]
                pos+=1
                if op in (0x24,0x2c):
                    pauses+=op==0x2c
                    continue
                if 0x20<=op<=0x23:
                    op = op*256+text[pos]
                    pos+=1
                check(windows.Op(0,op).glyph and op in glyphs,f'Non-text {i:03X} {op:X}')
                letters.append(glyphs[op])
            check(japanese(''.join(letters))==japanese(ja)!='',f'Japanese mismatch {i:03X}')
            # Inside this manifest 4D is a standalone window preset, never an argument.
            small = 0x4d in pre or i in NARROW
            width,height = (9,3) if small else (14,4)
            for direction in range(4):
                check(windows.dimensions(cart,4+8*small+direction)==(width,height),'Speaker window')
            trailing = i==0x5c6
            check(not trailing or text.endswith(b'\x2c'),'Final wait')
            screens = pages(en,width,height,min_pages=1+pauses-trailing)
            rows[i] = dict(line=line,label=label,ja=ja,en=en,pre=pre,post=post,wait=trailing,
                           width=width,height=height,pages=screens,native=pauses)
    return rows


def compile_row(row):
    script = field_blocks.Script()
    script.raw(row['pre'])
    for j,lines in enumerate(row['pages']):
        if j:
            script.raw(NEXT)
        script.rows(lines,row['width'],row['height'])
    if row['wait']:
        script.raw(b'\x2c')
    script.raw(row['post'])
    return script


def changes(cart):
    return field_blocks.edits(cart,{i:compile_row(row) for i,row in source(cart).items()})


def trial():
    cart = base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


CASES = (0x008,0x04d,0x079,0x0a1,0x0ba,0x0ef,0x5c6,0x66a,0x6b1,0x5d8,0x981)


def folder(cart,i):
    return ROOT/r.sha(cart)[:8]/(f'{i:03X}'+('-flags' if i in (0x04d,0x0ba) else ''))


def capture(cart,events=CASES):
    from . import teak_trade
    bounds = list(sfc.event_ranges(r.rom_bytes()))
    for i in events:
        path = folder(cart,i)
        if path.exists():
            continue
        _,_,lo,hi = bounds[i]
        print(path,flush=True)
        teak_trade.capture(path,cart,script='residents.lua',
            extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}'))
