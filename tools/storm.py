"""Two-page storm speech following Julian's first English sentence."""
import hashlib

from . import cartridge, latin, opening, opening_english as first, opening_fit, opening_relocation as move, relocation
from .remaster import check

SOURCE, SIZE = 0x3C1484, 24
START = move.START + SOURCE - opening.START + first.GROWTH
REOPEN = (b"\x2A", bytes.fromhex("3C 00 10 23"), bytes.fromhex("4F 30 0A 05"))
BLOCKS = ((9,), (7,6,6))
GROWTH = 117
CASES = {**move.CASES, "hold": 0}


def reference(name):
    return "julian" if name == "hold" else name


def delay(name):
    return 0 if CASES[name] in move.NEIGHBORS else (120 if name == "hold" else 60)


def program(rom, layout, study):
    opening.validate([ins for _,_,ins in layout])
    speeches = [(pos,n) for pos,n,ins in layout if ins.op == "speech"]
    check(speeches[:2] == [(first.SOURCE,first.SIZE),(SOURCE,SIZE)], "Wrong storm speech boundaries")
    intro, glyphs = first.compile_page(study)
    window = study["windows"]["ellen"]
    lines = window["pages"]
    check(window["line"] == opening.LINES[1] and window["offset"] == f"{SOURCE:06X}"
          and window["original_bytes"] == SIZE and
          [[opening_fit.width(t) for t in page] for page in lines] == [[131],[97,84,87]],
          "Unexpected storm layout")
    # Keep the existing Julian glyph indices stable, then append new letters.
    chars = set("".join("".join(page) for page in lines))
    glyphs.update({c: latin.OPENING[c] for c in sorted(chars)})
    check(rom[SOURCE-8:SOURCE] == b"".join(REOPEN[1:]), "Unexpected window position or tail")
    data = bytearray()
    pages = [intro]
    for rows, counts in zip(lines, BLOCKS):
        if data:
            data.extend(b"".join(REOPEN))
        tokens = []
        for text,count in zip(rows,counts):
            if tokens:
                tokens.append(b"\x24")
            tokens.extend(cartridge.encode_blocks(text, count, glyphs))
        tokens.append(b"\x2C")
        pages.append(first.Page(tuple(rows),tuple(tokens),START+len(data)))
        data.extend(b"".join(tokens))
    check(len(data) == SIZE+GROWTH, "Wrong storm program length")
    script = (rom[opening.START:first.SOURCE] + b"".join(intro.tokens)
              + rom[first.SOURCE+first.SIZE:SOURCE] + data + rom[SOURCE+SIZE:opening.END])
    return script, tuple(pages), glyphs


def build(rom, layout, study):
    script, pages, glyphs = program(rom, layout, study)
    window = study["windows"]["ellen"]
    edits = relocation.event_edits(rom, opening, move.CODE, move.START, script)
    routine, widths, masks = cartridge.renderer(rom, edits, glyphs, (first.FIRST&65535, first.PAUSE&65535),
                                                (START&65535, (START+SIZE+GROWTH-1)&65535))
    image, report = relocation.apply(rom, edits, move.START+len(script),event=opening.EVENT,start=move.START)
    report.update(line=window["line"], widths=window["widths"], script_bytes=len(script),
                  speech_bytes=SIZE+GROWTH, glyphs=len(widths), mask_bytes=len(masks), renderer_bytes=len(routine))
    return image, pages, report


def verify_render(folder, pages, route, rows, extra_reads=(), sarah_pause=0xE21E, width_pos=cartridge.WIDTHS):
    extra = [r for page in pages[1:] for r in first.block_reads(page,0x2A22)]
    result = first.verify_render(folder,pages[0],route,rows,[*extra,*extra_reads],width_pos)
    if route in move.NEIGHBORS:
        return result
    for key,index,pc in (("storm",1,"E198"), ("ellen",2,"E1FA"), ("together",2,f"{sarah_pause:04X}")):
        page = pages[index]
        data = (folder/f"first/{key}.bin").read_bytes()
        frame = first.verify_tiles(data,page,BLOCKS[index-1])
        pauses = [f for f,k,v in rows if k=="step" and v==f"FC{pc} 2C"]
        check(pauses == [frame-7], f"Wrong {key} capture frame")
        shot = folder/f"first/{key}.png"
        pixels = first.panel(shot,16)
        ink = bytes(p == (255,255,255) for p in pixels.getdata())
        result["first/"+key] = "144x48 "+hashlib.sha256(ink).hexdigest()
    check((folder/"first/ellen.bin").read_bytes()[2:] == (folder/"first/together.bin").read_bytes()[2:],
          "Sarah changed Ellen's tile map or patterns")
    return result


def expected_pages(pages, start, turn, julian):
    """Predict the two speech streams and the stock window transition."""
    def dispatch(frame, pos, token):
        yield frame, "step", f"{relocation.BUS+pos:06X} {token[0]:02X}"
        if julian:
            yield frame, "fetch", f"{pos&65535:04X}"

    for frame,(pos,token) in enumerate(pages[1].dispatches(),start):
        yield from dispatch(frame,pos,token)
    yield turn, "confirm", "A"
    pos += 1  # after the first pause
    for wait,token in zip((2,5,8),REOPEN):
        yield from dispatch(turn+wait,pos,token)
        pos += len(token)
    for frame,(pos,token) in enumerate(pages[2].dispatches(),turn+9):
        yield from dispatch(frame,pos,token)
    if julian:
        yield turn+40, "screen", "ellen"
    yield turn+60, "confirm", "A"


def later_row(name, row):
    frame,kind,value = row
    frame += delay(name)
    # A delayed confirmation on unmodified Japanese Rev 1 reproduces these
    # transition frames. The tavern text and all later reads keep the full delay.
    if kind in ("selector","event","caller"):
        target = value.split()[0]
        if name in ("tavern-julian","tavern-sarah") and target in ("849","84A"):
            frame += 2
        if name in ("tavern-ellen","tavern-thomas") and target == "849":
            frame -= 1
    if kind in ("step","fetch"):
        field,sep,args = value.partition(" ")
        pos = int(field,16)
        if len(field) == 4:
            if 0xE186 <= pos < 0xE24E:
                value = f"{pos+GROWTH:04X}"
        elif 0xFCE186 <= pos < 0xFCE24E:
            value = f"{pos+GROWTH:06X}"+sep+args
    return frame,kind,value


def compare_traces(name, pages, before, after):
    """Use the first-line cartridge as the reference everywhere outside Ellen."""
    if not delay(name):
        relocation.compare_rows(before, after)
        return {}
    def find(address):
        matches = [i for i,(_,k,v) in enumerate(before) if k=="step" and v.startswith(address+" ")]
        check(len(matches) == 1, f"Missing or repeated reference dispatch at {address}")
        return matches[0]

    begin, resume = find("FCE16E"), find("FCE186")
    check(begin < resume and before[resume][2] == "FCE186 4B", "Bad storm reference")
    start = before[begin][0]
    turn = before[resume][0]+delay(name)-62
    expected = []
    for frame,kind,value in before[:begin]:
        if kind=="event" and value=="846 FC E060 E24E":
            value = "846 FC E060 E2C3"
        expected.append((frame,kind,value))
    expected.extend(expected_pages(pages, start, turn, reference(name)=="julian"))
    expected.extend(later_row(name,row) for row in before[resume:])
    relocation.compare_rows(expected, after)
    return {"presses": [turn,turn+60], "pauses": [start+9,turn+30], "delay": delay(name),
            "handoff": next(f for f,k,v in after if k=="event" and v.startswith("848 "))}


def verify_pairs(root, read_trace, pages):
    preview = root/"mesen-fit-julian/preview"
    pairs = {}
    for name in CASES:
        folder = root/("mesen-storm-"+name)
        baseline = root/("mesen-first-"+reference(name))
        pairs[name] = compare_traces(name,pages,read_trace(baseline),read_trace(folder))
        if delay(name):
            for shot, key, x in (("page","julian",96), ("storm","storm",16),
                                 ("ellen","ellen",16), ("together","sarah",16)):
                pixels = first.panel(folder/f"first/{shot}.png",x)
                check(pixels.tobytes() == first.panel(preview/f"{key}.png",x).tobytes(),
                      f"{name} {shot} differs from preview")
    return pairs
