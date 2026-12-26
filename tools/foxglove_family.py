"""The Rzhyev household in Ryblov. All four NPC scripts are plain speech."""
from contextlib import closing
import json
import sqlite3

from . import cartridge, cosmos as p, lily as parent
from .remaster import check

r, f = parent.r, parent.town.f
ROOT = r.WORK / 'foxglove/family'
REGIONS = ((0x7563c0, 0x756650, (0x709, 0x70a, 0x70b)),
           (0x756d00, 0x756f58, (0x70c,)))
ACTORS = {0x709: 0x389fa0, 0x70a: 0x38a07f, 0x70b: 0x38a088, 0x70c: 0x38a08f}
LINES = {0x709: 46724, 0x70a: 46731, 0x70b: 46740, 0x70c: 46749}
PAGES = {
    46724: (('You may call me Alexei Rzhyev.', 'My youngest daughter,',
             'Tatyana, has gone missing.'),),
    46731: (('I am Nikolai Rzhyev.', 'All business here is conducted',
             'under my watchful eye.'),),
    46740: (("I'm Vera, eldest daughter", 'of House Rzhyev.',
             'My younger sister, Tatyana,', 'is more than 30 years my junior.'),),
    46749: (('Boris Rzhyev. Pleased to', 'make your acquaintance.'),
            ('My brother Nikolai is due to inherit', 'everything from Father, leaving me',
             'scarce an aurum to my name.'),
            ('Is that any way to reward', 'someone who has faithfully',
             'carried out his familial duties?')),
}


def source(cart):
    stock = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK / 'rs3.sqlite').as_uri()+'?mode=ro', uri=True)) as db:
        glyph = {bytes.fromhex(k): v for k, v in db.execute('select code,glyph from glyphs')}
        rows = {n: (json.loads(j), json.loads(e)) for n, j, e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 46724 and 46749')}
    check(set(rows) == set(PAGES) == set(LINES.values()), 'Changed family inventory')
    source_ranges = {n: (a, b) for n, _, a, b in f.sfc.event_ranges(stock)}
    for n, line in LINES.items():
        actor = ACTORS[n]
        check(cart[actor:actor+2] == n.to_bytes(2, 'little'), 'Changed Rzhyev speaker')
        start, end = source_ranges[n]
        check(cart[start:end] == stock[start:end], 'Changed native family speech')
        jp, en = rows[line]
        native = ''.join(glyph[t] for t in f.sfc.tokenize(stock[start:end]) if t != b'\x24')
        if n == 0x709:
            native = native.replace('ですすえ娘', 'です。すえ娘')
        check(native == ''.join(jp).replace('*newline', ''), f'Changed Japanese {line}')
        pages = ''.join(en).replace('*newline', ' ').split('*pause')
        check([' '.join(page.split()) for page in pages] == [' '.join(page) for page in PAGES[line]],
              f'Changed Steam speech {line}')


def event(cart):
    check(r.sha(cart) == parent.SHA, 'Expected Lily')
    source(cart)
    stock, free = r.rom_bytes(), p.free(p.n.read())
    marks, events, edits, paths, waits = [], {}, [], {}, {}
    for number in range(3072):
        lo, bank, hi = f.event_direct.SLOT.unpack_from(cart, f.slot(number))
        if bank == 0x75:
            check(all(hi+0x750000 < a or lo+0x750000 >= b for a, b, _ in REGIONS),
                  f'Family selector overlap {number:03X}')
    for first, stop, group in REGIONS:
        check(any(a <= first < stop <= b for a, b in free)
              and cart[first:stop] == stock[first-0x400000:stop-0x400000], 'Occupied family pool')
        data = bytearray()
        for n in group:
            start = first + len(data)
            paths[n], waits[n] = [], []
            for i, page in enumerate(PAGES[LINES[n]]):
                if i:
                    data.extend(bytes.fromhex('2c4f40'))
                check(1 <= len(page) <= 4, 'Unexpected family row count')
                for j, text in enumerate(page):
                    if j:
                        data.append(0x24)
                    width = f.batch.width(text)
                    check(width <= 208, f'Long row {text}')
                    for block in cartridge.encode_blocks(text, (width+15)//16, f.batch.FONT, limit=14):
                        paths[n].append(first+len(data))
                        marks.append(first+len(data))
                        data.extend(block)
                waits[n].append(first+len(data))
            end = first+len(data)
            check(cart[f.slot(n):f.slot(n)+5] == bytes(5), 'Changed family selector')
            events[n] = (start, end)
            edits.append((f.slot(n), f.event_direct.SLOT.pack(start & 65535, 0x75, end & 65535)))
            data.append(0)
        check(first+len(data) <= stop, 'Overflow in family pool')
        at = p.LOW + (first-0x750000)//8
        bits = bytearray((len(data)+7)//8)
        for m in marks:
            if first <= m < stop:
                bits[(m-first)//8] |= 1 << (m%8)
        check(cart[at:at+len(bits)] == bytes(len(bits)), 'Occupied family markers')
        edits.extend(((first, bytes(data)), (at, bytes(bits))))
    return dict(marks=marks, events=events, edits=edits, paths=paths, waits=waits)


def build(cart):
    return p.q.yew.join(cart, cart, event(cart)['edits'])
