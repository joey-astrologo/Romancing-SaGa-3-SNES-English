"""Verify the Rev 1 room font from ROM glyphs to BG3 and selection palettes."""
import json
import struct

from . import latin, room
from .remaster import check

FONT = 0x2C0000
MAP = 0x2942  # word address of the upper-left text tile
TILES = 0x6000  # byte address of BG3 pattern data
SLOTS = 9
ROWS = 3
PREVIEW_BLOCKS = 8


def source(code):
    check(0x50 <= code <= 0xFF or 0x2000 <= code <= 0x23FF, "Invalid room glyph")
    index = code - (0x50 if code < 0x2000 else 0x2000)
    return FONT + (index // 8)*256 + (index % 8)*16


def glyph(rom, code):
    base = source(code)
    for y in range(15):
        pos = base + (y//8)*128 + y%8
        for x in range(16):
            if rom[pos + (x//8)*8] & (128 >> (x%8)):
                yield x+1, y+1


def tiles(pixels, blocks, *, limit=SLOTS, transparent=False):
    """Build two rows of SNES 2bpp tiles in display order."""
    check(1 <= blocks <= limit <= 14, "Invalid row width")
    edge = {(x+dx,y+dy) for x,y in pixels for dx,dy in ((0,-1),(0,1),(-1,0),(1,0))}
    check(all(0 <= x < blocks*16 and 0 <= y < 16 for x,y in edge), "Clipped outline")
    data = bytearray(blocks*64)
    for y in range(16):
        for x in range(blocks*16):
            level = 3 if (x,y) in pixels else 1 if (x,y) in edge else 2 if not transparent and (x+y)%2 == 0 else 0
            a = (y//8)*blocks*32 + x//8*16 + y%8*2
            data[a] |= (level & 1) << (7-x%8)
            data[a+1] |= (level >> 1) << (7-x%8)
    return bytes(data)


def english(db):
    lines = []
    for line, controls in zip(room.LINES, (["*pause", "*newline"], ["*newline"], [])):
        record = db.execute("SELECT en_cells FROM messages WHERE line=?", (line,)).fetchone()
        check(record and record[0], f"Missing English at {line}")
        cells = json.loads(record[0])
        check([s for s in cells if s.startswith("*")] == controls, f"Changed controls at {line}")
        text = "".join(s for s in cells if not s.startswith("*"))
        pixels, width = latin.compose(text)
        check(width <= PREVIEW_BLOCKS*16, f"Preview overflow at {line}")
        lines.append((text, width, tiles(pixels, PREVIEW_BLOCKS)))
    return lines


def block_tile(index):
    """First tile of a 16x16 block in the 16-tile-wide pattern atlas."""
    return 0x80 + index//8*32 + index%8*2


def japanese(rom):
    """Model this window's two prompt lines, two choices and glyph reads."""
    ranges = [(0x08CF,0x08D2), (0x08D3,0x08DC), (0x08E0,0x08E9), (0x08EB,0x08F3)]
    expected = []
    lines = []
    first = 0
    for line, (pc, end) in enumerate(ranges):
        row = min(line, ROWS-1)  # Fourth line scrolls the first off the top.
        x = 0
        pixels = set()
        while pc < end:
            pos = 0x3B0000 + pc
            size = 2 if 0x20 <= rom[pos] <= 0x23 else 1
            code = int.from_bytes(rom[pos:pos+size], "big")
            pc += size
            # Cursor points at the next block. A partial block remains writable.
            column = (x+15)//16
            check(column < SLOTS, "Japanese row overflow")
            base = source(code) + 0xC00000
            reads = [base + y//8*128 + y%8 + shift for y in range(15) for shift in (0,8)]
            expected.append([pc, code, ROWS*256+SLOTS, row*256+column,
                             MAP+row*64+column*2, x%16, *reads])
            pixels.update((x+dx,dy) for dx,dy in glyph(rom, code))
            x += 14
        check(pc == end, "Split glyph at line end")
        blocks = (x+15)//16
        lines.append((first,tiles(pixels,blocks)))
        first += blocks
    return expected, lines


def verify_snapshot(snapshot, lines, selected, screenshot=None):
    """Resolve BG3 map entries to tile bytes, then check visible lettering."""
    check(len(snapshot) == 384+2048+68, "Bad BG3 snapshot size")
    if screenshot is not None:
        from PIL import Image
        with Image.open(screenshot) as image:
            check(image.size == (256,224), "Wrong room resolution")
            rgb = image.convert("RGB")
    for row, (first, expected) in enumerate(lines):
        blocks = len(expected)//64
        highlighted = selected is not None and row == selected+1
        attr = 0x2C00 if highlighted else 0x2400
        origins = [attr+block_tile(first+i) for i in range(blocks)]
        if selected is not None and row:
            slot = row-1
            count, *entries = struct.unpack_from("<16H", snapshot, 2432+slot*32)
            check(count == blocks and entries[:count] == origins, "Wrong option block list")
            check(struct.unpack_from("<H", snapshot, 2496+slot*2)[0] == MAP+64*row,
                  "Wrong option origin")
        actual = bytearray()
        for half in range(2):
            for col in range(2*blocks):
                pos = row*128 + half*64 + 4 + col*2
                tile, = struct.unpack_from("<H",snapshot,pos)
                check(tile == origins[col//2]+col%2+half*16, f"Wrong BG3 map or palette on row {row}")
                start = 384 + ((tile & 1023)-0x80)*16
                actual.extend(snapshot[start:start+16])
        check(actual == expected, f"BG3 pattern mismatch on row {row}")
        if screenshot is not None:
            for y in range(16):
                for x in range(SLOTS*16):
                    pos = y//8*blocks*32 + x//8*16 + y%8*2
                    ink = x < blocks*16 and bool(expected[pos] & expected[pos+1] & (128 >> (x%8)))
                    r,g,b = rgb.getpixel((16+x,79+row*16+y))
                    visible = r == 255 and g == b
                    check(visible == ink and (not ink or (g < 255) == highlighted),
                          f"Unexpected lettering on row {row} at {x},{y}")


def verify(folder, rom, selected, preview=None):
    expected, lines = japanese(rom)
    trace = [[int(field,16) for field in row.split()]
             for row in (folder/"font.tsv").read_text().splitlines()]
    check(len(trace) == len(expected), "Wrong glyph count")
    for i, (actual, wanted) in enumerate(zip(trace, expected)):
        check(actual == wanted, f"Glyph {i} has wrong code, cursor or ROM reads")
    verify_snapshot((folder/"prompt.bin").read_bytes(), lines[:2], None, folder/"prompt.png")
    verify_snapshot((folder/"original.bin").read_bytes(), lines[1:], 0)
    menu = lines[1:]
    if preview:
        menu = [(i*PREVIEW_BLOCKS, data) for i,(_,_,data) in enumerate(preview)]
    verify_snapshot((folder/"options.bin").read_bytes(), menu, selected, folder/"options.png")
