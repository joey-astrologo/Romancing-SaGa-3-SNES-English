"""Measure event 846 against the local remaster and prepare isolated BG3 previews."""
from functools import lru_cache
import json
import struct

from . import cartridge, font, latin, opening, relocation, sfc
from .remaster import check

NAME = "*NPCname $02"
SLOT = "{name}"
CUSTOM = bytes.fromhex("8CA88283848586AD")
WIDTH = 16 * font.SLOTS
# Active window offset, first map word. Checked on every Japanese glyph in Mesen.
WINDOWS = {
    "julian": (0, 0x2A2C), "ellen": (0, 0x2A22), "sarah": (64, 0x2884),
    "thomas": (64, 0x288C), "name_token": (0, 0x2A22),
    "laughter": (64, 0x2A28), "rain": (0, 0x2A28),
}


def width(text):
    return latin.compose(text, latin.OPENING)[1] if text else 0


def wrap(text, name_width=0):
    """Keep words and the name intact. Minimize row count, then uneven widths."""
    words = text.split(" ")
    check(all(words) and (SLOT not in text or (words.count(SLOT) == 1 and name_width > 0)),
          "Invalid spacing or name")
    sizes = [name_width if word == SLOT else width(word)-1 for word in words]
    check(max(sizes) < WIDTH, "Word exceeds window")

    @lru_cache(None)
    def best(start):
        if start == len(words):
            return 0, 0, ()
        options = []
        used = 1
        for i in range(start, len(words)):
            used += sizes[i] + (4 if i > start else 0)
            if used > WIDTH:
                break
            rows, penalty, tail = best(i+1)
            options.append((rows+1, penalty+(WIDTH-used)**2, (" ".join(words[start:i+1]), *tail)))
        return min(options)

    return list(best(0)[2])


def source(db, line, offset, size, ins):
    row = db.execute("""SELECT ja_cells,en_cells FROM messages JOIN event_instructions USING(line)
                        WHERE event_id=? AND line=? AND offset=? AND size=? AND opcode='speech'""",
                     (opening.EVENT, line, offset, size)).fetchone()
    check(row and row[1] and tuple(sfc.symbols(json.loads(row[0]))) == ins.args,
          f"Wrong opening match at line {line}")
    cells = [c for c in json.loads(row[1]) if c]
    expected = {59200: ["*pause", "*newline", "*pause"], 59231: [NAME, "*pause"],
                59246: ["*newline", "*pause"]}.get(line, ["*pause"])
    check([c for c in cells if c.startswith("*")] == expected and cells[-1] == "*pause",
          f"Unexpected controls at line {line}")
    if line == 59200:
        check(len(cells) == 5 and cells[1:3] == expected[:2], "Changed storm pause")
        return [cells[0], cells[3]]
    if line == 59246:
        check(cells[0] == "*newline", "Lost leading laughter row")
        cells = cells[1:]
    return ["".join(SLOT if c == NAME else c for c in cells[:-1])]


def budget(pages):
    """Count one row delimiter or pause per row. Keep 4A 02 as a live command."""
    flat = blocked = 0
    for page in pages:
        check(1 <= len(page) <= font.ROWS, "Too many rows")
        for text in page:
            flat += len(text.replace(SLOT, "xx")) + 1
            blocked += 1
            if text == SLOT:
                blocked += 2
            elif text:
                check(SLOT not in text, "Name needs an independent row for prepacked blocks")
                blocks = (width(text)+15)//16
                blocked += sum(map(len, cartridge.encode_blocks(text, blocks, latin.OPENING)))
    return flat, blocked


def measure(db, rom, layout):
    name = db.execute("SELECT en FROM strings WHERE category='characters' AND id=3 AND ja='サラ'").fetchone()
    check(name and name[0] == "Sarah", "Changed default name")
    default = name[0]
    speeches = [record for record in layout if record[2].op == "speech"]
    check(len(speeches) == len(WINDOWS), "Missing opening window")
    compact = packed = 0
    windows = {}
    alphabet = set(default)
    for key, line, record in zip(WINDOWS, opening.LINES, speeches):
        offset, size, ins = record
        parts = source(db, line, *record)
        raw = " ".join(parts)
        alphabet.update(raw.replace(SLOT, ""))
        pages = [wrap(part, width(default)-1) for part in parts]
        shared = pages
        if key == "name_token":
            prefix, suffix = raw.split(SLOT)
            # A separate name row avoids baking a fixed width into the suffix.
            shared = [wrap(prefix.rstrip()), [SLOT, *wrap(suffix.lstrip())]]
            check(prefix.endswith(" ") and suffix.startswith(" "), "Lost name boundaries")
        if key == "laughter":
            # Keep the leading newline and approximate the centered three-tail window.
            pages[0] = ["", " "*round((WIDTH-width(raw))/8) + raw]
        for variant in (pages, shared):
            check(" ".join(" ".join(row.strip() for row in page).strip() for page in variant) == raw,
                  f"Words lost at line {line}")
            check(all(len(p) <= font.ROWS for p in variant), "Page overflow")
        flat, blocks = budget(shared)
        compact += flat
        packed += blocks
        windows[key] = dict(line=line, offset=f"{offset:06X}", original_bytes=size,
                            unwrapped=[width(p.replace(SLOT, default)) for p in parts],
                            minimum_rows=len(wrap(raw, width(default)-1)) + int(key == "laughter"),
                            pages=pages, widths=[[width(t.replace(SLOT, default)) for t in p] for p in pages],
                            flat_bytes=flat, block_bytes=blocks)
        if key == "name_token":
            limit = max(n for n in range(1, WIDTH) if len(wrap(raw, n)) <= font.ROWS)
            windows[key].update(shared=shared, max_advance=limit, default_advance=width(default)-1,
                                custom_advance=14*len(CUSTOM), longest_rows=len(wrap(raw, 14*len(CUSTOM))),
                                wide_latin_rows=len(wrap(raw, 8*latin.letter("W")[1])))
    extra = sorted(alphabet-set(latin.GLYPHS))
    check(set(latin.OPENING) == alphabet | set(latin.GLYPHS), "Opening alphabet drift")
    fixed = sum(size for _,size,ins in layout if ins.op != "speech")
    bank = relocation.banks(rom)["3C"]
    return dict(event="846", default=default, windows=windows, added=extra, glyphs=len(latin.OPENING),
                fixed_bytes=fixed, flat_event=fixed+compact, block_event=fixed+packed,
                font_bytes=65*len(latin.OPENING), extra_font_bytes=65*len(extra),
                fc_start=f"{bank['end']:06X}", fc_bytes=bank["ff_bytes"])


def ink(text, rom, default):
    if text == SLOT and not default:
        return {(i*14+x, y) for i,code in enumerate(CUSTOM) for x,y in font.glyph(rom, code)}
    text = text.replace(SLOT, default)
    return latin.compose(text, latin.OPENING)[0] if text else set()


def previews(report, rom, renamed):
    """Map each capture to its end frame and all windows visible together."""
    def panel(key, index=0, shared=False):
        w = report["windows"][key]
        page = w["shared" if shared else "pages"][index]
        rows = [ink(t, rom, "" if renamed else report["default"]) for t in page]
        return WINDOWS[key][1], rows + [set()]*(font.ROWS-len(rows))

    if renamed:
        return {"custom": (1948, [panel("thomas"), panel("name_token", 1, shared=True)])}
    return {"julian": (1308, [panel("julian")]), "storm": (1485, [panel("ellen")]),
            "ellen": (1491, [panel("ellen", 1)]),
            "sarah": (1545, [panel("ellen", 1), panel("sarah")]),
            "thomas": (1615, [panel("thomas")]),
            "name_token": (1655, [panel("thomas"), panel("name_token")]),
            "lead": (1661, [panel("thomas"), panel("name_token", shared=True)]),
            "laughter": (1725, [panel("laughter")]), "rain": (1785, [panel("rain")])}


def hold_frames(key):
    # The first preview follows a Japanese capture at 1300. Give Mesen
    # six frames to refresh before the blinking arrow appears near 1312.
    return {"julian": 6, "custom": 3}.get(key, 5)


def write_previews(folder, plan):
    with (folder/"layout.bin").open("wb") as stream:
        for key, (frame, panels) in plan.items():
            stream.write(struct.pack("<HBBB", frame, len(key), len(panels), hold_frames(key)) + key.encode("ascii"))
            for origin, rows in panels:
                stream.write(struct.pack("<H", origin))
                for pixels in rows:
                    stream.write(font.tiles(pixels, font.SLOTS))


def glyph_trace(rom, layout, renamed):
    """Predict each FF:1F7C call, including nested reads and automatic wrapping."""
    name = CUSTOM if renamed else rom[0x3D1490:0x3D1498].rstrip(b"P")
    speeches = [(p, n) for p, n, ins in layout if ins.op == "speech"]
    for (window, origin), (start, size) in zip(WINDOWS.values(), speeches):
        pc, x, row = start, 0, 0
        while pc < start+size-1:
            code = rom[pc]
            pc += 1
            if code == 0x24:
                x, row = 0, row+1
                continue
            if code == 0x4A:
                check(rom[pc] == 2, "Wrong name argument")
                pc += 1
                glyphs = [(0xD56E+i, c) for i,c in enumerate(name)]
            else:
                if 0x20 <= code <= 0x23:
                    code = code*256 + rom[pc]
                    pc += 1
                glyphs = [(pc & 0xFFFF, code)]
            for address, glyph in glyphs:
                if x+14 > WIDTH:
                    x, row = 0, row+1
                col = (x+15)//16
                yield (address, glyph, window, 0x309, row*256+col, origin+row*64+col*2, x%16)
                x += 14


def verify(folder, plan, rom, layout, renamed, trace):
    from PIL import Image
    import hashlib
    actual = [tuple(int(n, 16) for n in row.split())
              for row in (folder/"windows.tsv").read_text().splitlines()]
    check(actual == list(glyph_trace(rom, layout, renamed)), "Opening window geometry or glyph changed")
    steps = [(frame, value) for frame, kind, value in trace if kind == "step"]
    pauses = [(f, steps[i+1][0]) for i,(f,v) in enumerate(steps) if v.endswith(" 2C")]
    check(len(pauses) == 7, "Expected seven original speech pauses")
    check({p.stem for p in (folder/"preview").glob("*.png")} == plan.keys(), "Wrong preview inventory")
    results = {}
    for key, (frame, panels) in plan.items():
        speech = {"storm": "ellen", "lead": "name_token", "custom": "name_token"}.get(key, key)
        start, end = pauses[list(WINDOWS).index(speech)]
        check(start <= frame-hold_frames(key) and frame < end, f"{key} outside speech pause")
        mask = bytearray()
        with Image.open(folder/"preview"/(key+".png")) as shot:
            check(shot.format == "PNG" and shot.size == (256,224), "Wrong preview resolution")
            image = shot.convert("RGB")
            for origin, rows in panels:
                x, y = origin%32*8, (origin-0x2800)//32*8-1
                box = image.crop((x,y,x+WIDTH,y+48))
                visible = bytes(c == (255,255,255) for c in box.getdata())
                expected = bytearray(WIDTH*48)
                for row, pixels in enumerate(rows):
                    for dx,dy in pixels:
                        expected[(row*16+dy)*WIDTH+dx] = 1
                check(visible == expected, f"Incorrect preview ink in {key} at {origin:04X}")
                mask.extend(visible)
        results["preview/"+key] = f"{WIDTH}x{48*len(panels)} " + hashlib.sha256(mask).hexdigest()
    return results
