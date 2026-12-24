"""Cartridge pilot for the first two English rows of event 846."""
from dataclasses import dataclass
import hashlib
import struct

from . import cartridge, font, latin, opening, opening_fit, opening_relocation as move, relocation
from .remaster import check

SOURCE = 0x3C1430
SIZE = 17
FIRST = move.START + SOURCE - opening.START
GROWTH = 35
PAUSE = FIRST + SIZE + GROWTH - 1
BLOCKS = (5, 8)


@dataclass(frozen=True)
class Page:
    lines: tuple
    tokens: tuple
    start: int = FIRST

    def ink(self, line):
        return latin.compose(line, latin.OPENING)[0] if line else set()

    def dispatches(self):
        pos = self.start
        for token in self.tokens:
            yield pos, token
            pos += len(token)


def compile_page(study):
    window = study["windows"]["julian"]
    check(window["line"] == opening.LINES[0] and window["offset"] == f"{SOURCE:06X}"
          and window["original_bytes"] == SIZE and len(window["pages"]) == 1,
          "Wrong first speech")
    lines = tuple(window["pages"][0])
    check(len(lines) == 2 and [opening_fit.width(t) for t in lines] == [73, 73],
          "First speech layout changed")
    glyphs = {ch: latin.OPENING[ch] for ch in sorted(set("".join(lines)))}
    top, bottom = [tuple(cartridge.encode_blocks(line, 5, glyphs)) for line in lines]
    # Ten ink blocks plus a newline reach the pause three frames too soon.
    # Trailing empty blocks use the normal tile path and cost one frame each.
    page = Page(lines, (*top, b"\x24", *bottom, b"\x50", b"\x50", b"\x50", b"\x2C"))
    check(list(page.dispatches())[-1] == (PAUSE, b"\x2C"), "Unexpected first speech size")
    return page, glyphs


def build(rom, layout, study):
    page, glyphs = compile_page(study)
    opening.validate([ins for _,_,ins in layout])
    first = next((pos,n) for pos,n,ins in layout if ins.op == "speech")
    check(first == (SOURCE, SIZE), "Unexpected speech boundaries")
    script = rom[opening.START:SOURCE] + b"".join(page.tokens) + rom[SOURCE+SIZE:opening.END]
    edits = relocation.event_edits(rom, opening, move.CODE, move.START, script)
    routine, widths, masks = cartridge.renderer(rom, edits, glyphs, (FIRST & 65535, PAUSE & 65535))
    image, report = relocation.apply(rom, edits, move.START+len(script), event=opening.EVENT, start=move.START)
    report.update(line=opening.LINES[0], script_bytes=len(script), speech_bytes=SIZE+GROWTH,
                  glyphs=len(widths), mask_bytes=len(masks), renderer_bytes=len(routine),
                  widths=[opening_fit.width(t) for t in page.lines])
    return image, page, report


def original_trace(rows, page, rom):
    """Pair the 15 English dispatches with the same frame slots in Japanese.

    Validate each cursor and opcode before mapping it. All subsequent commands
    must match after removing the extra 35 bytes. RAM cursors never move.
    """
    targets = {}
    pc = SOURCE
    for pos, token in page.dispatches():
        targets[pos] = (token[0], move.START + pc - opening.START, rom[pc])
        pc += 2 if 0x20 <= rom[pc] <= 0x23 else 1
    check(pc == SOURCE+SIZE, "Wrong speech dispatch count")
    result = []
    for frame, kind, value in rows:
        if kind == "event" and value.startswith("846 "):
            check(value == "846 FC E060 E24E", "Unexpected English opening bounds")
            value = "846 FC E060 E22B"
        elif kind in ("step","fetch"):
            field, sep, args = value.partition(" ")
            short = kind == "fetch" and len(field) == 4
            address = int(field,16)
            if short:
                address += 0x7E0000 if 0xD56D <= address < 0xD575 else 0xFC0000
            if not 0x7ED56D <= address < 0x7ED575:
                pos = address - relocation.BUS
                check(move.START <= pos < move.END+GROWTH, "Outside English opening")
                if FIRST <= pos <= PAUSE:
                    check(pos in targets, "Dispatched inside English block")
                    marker, pos, jp = targets[pos]
                    if kind == "step":
                        check(args == f"{marker:02X}", "Wrong English marker")
                        args = f"{jp:02X}"
                elif pos > PAUSE:
                    pos -= GROWTH
                value = (f"{pos&65535:04X}" if short else f"{relocation.BUS+pos:06X}") + sep + args
        result.append((frame, kind, value))
    return move.original_trace(result)


def block_reads(page, origin=0x2A2C, window=0):
    row = col = 0
    for pos, token in page.dispatches():
        if token == b"\x24":
            row, col = row+1, 0
        elif token not in (b"\x2C", b"\x4A\x02"):
            refs = [relocation.BUS+cartridge.WIDTHS+c-128+i for c in token[1:] for i in (0,1)]
            yield [pos%65536+1, token[0], window, 0x309, row*256+col, origin+row*64+col*2, *refs]
            col += 1
            if col == font.SLOTS:
                row, col = row+1, 0


def verify_tiles(data, page, blocks=BLOCKS, *, starts=None, name_ink=None, slots=font.SLOTS, height=3, tile_ids=None, transparent=False):
    stride = 4*slots
    check(len(data) == 2+stride*height*18 and len(page.lines) <= height, "Missing opening tiles")
    for row, line in enumerate(page.lines + ("",)*(height-len(page.lines))):
        if line == opening_fit.SLOT:
            check(name_ink, "Missing name pixels")
            ink = name_ink
        else:
            ink = page.ink(line)
        expected = font.tiles(ink, slots, limit=slots, transparent=transparent)
        for i in range(stride):
            half, col = divmod(i,2*slots)
            tile, pattern = struct.unpack_from("<H16s",data,2+(row*stride+i)*18)
            if row < len(blocks) and col//2 < blocks[row]:
                index = (starts[row] if starts else sum(blocks[:row])) + col//2
                if tile_ids is not None:
                    index = tile_ids[row][col//2]
                check(tile == 0x2400+font.block_tile(index)+col%2+16*half, "Wrong opening tile map")
            check(pattern == expected[i*16:i*16+16], f"Wrong opening pattern at {row},{i}")
    return int.from_bytes(data[:2],"little")


def panel(path, left=96, top=135):
    from PIL import Image
    with Image.open(path) as image:
        check(image.size == (256,224), "Wrong opening resolution")
        return image.convert("RGB").crop((left,top,left+144,top+48))


def verify_render(folder, page, route, rows, extra_reads=(), width_pos=cartridge.WIDTHS):
    check(not any((folder/f).exists() for f in ("layout.bin","latin.bin","preview")),
          "Unexpected opening preview data")
    reads = [[int(n,16) for n in row.split()] for row in (folder/"blocks.tsv").read_text().splitlines()]
    if route in move.NEIGHBORS:
        check(not reads and not any((folder/"first").iterdir()), "English text outside opening")
        return {}
    expected = [*block_reads(page), *extra_reads]
    if width_pos != cartridge.WIDTHS:
        # The first six fields describe the destination, the rest are bus reads.
        for row in expected:
            row[6:] = [addr+width_pos-cartridge.WIDTHS for addr in row[6:]]
    check(reads == expected, "Wrong opening renderer reads")
    frame = verify_tiles((folder/"first/tiles.bin").read_bytes(), page)
    steps = [(f,v) for f,k,v in rows if k=="step"]
    pauses = [i for i,(_,v) in enumerate(steps) if v=="FCE12A 2C"]
    check(len(pauses)==1 and pauses[0]+1 < len(steps), "Missing opening pause")
    i = pauses[0]
    check(frame == steps[i][0]+3 and frame < steps[i+1][0] and steps[i+1][1]=="FCE12B 2A",
          "Opening capture outside pause")
    ink = bytes(p == (255,255,255) for p in panel(folder/"first/page.png").getdata())
    return {"first/page": "144x48 "+hashlib.sha256(ink).hexdigest()}


def verify_pairs(root, read_trace, page, rom):
    preview = panel(root/"mesen-fit-julian/preview/julian.png")
    pairs = {}
    for name, route in move.CASES.items():
        folder = root/("mesen-first-"+name)
        rows = read_trace(folder)
        baseline = read_trace(root/("mesen-"+move.reference(name)))
        relocation.compare_rows(baseline, original_trace(rows, page, rom))
        info = {"trace_rows": len(baseline)}
        if route in opening.PARTY:
            check(panel(folder/"first/page.png").tobytes() == preview.tobytes(),
                  f"Cartridge differs from preview on {name}")
            if name == "julian":
                check(panel(folder/"julian.png").tobytes() == preview.tobytes(), "Julian panel changed")
            info["pause"] = next(f for f,k,v in rows if k=="step" and v=="FCE12A 2C")
            info["handoff"] = next(f for f,k,v in rows if k=="event" and v.startswith("848 "))
        pairs[name] = info
    return pairs
