"""Two pages around the stock player-name substitution in opening event 846."""
import hashlib

from . import cartridge, font, latin, opening, opening_english as first, opening_fit as fit
from . import opening_relocation as move, relocation, storm
from .remaster import check

SOURCE, SIZE = 0x3C1509, 10
START = move.START + SOURCE - opening.START + first.GROWTH + storm.GROWTH
TOKEN = b"\x4A\x02"
GROWTH = 100


def default_masks(text, glyphs=None, blocks=2):
    """Precomposed 16x16 blocks, each in left/right column order for the stock blitter."""
    pixels, width = latin.compose(text, latin.OPENING if glyphs is None else glyphs)
    check(16 < width <= 16*blocks, "Default name must fit its draws")
    data = bytearray(font.tiles(pixels, blocks, limit=14))
    # The game applies the checkerboard background during transfer.
    for i in range(1,len(data),2):
        data[i] &= data[i-1]
    return b"".join(data[16*i:16*i+16] for col in range(2*blocks) for i in (col,col+2*blocks))


def program(rom, layout, study):
    script, pages, glyphs = storm.program(rom, layout, study)
    window = study["windows"]["name_token"]
    shared = window["shared"]
    check(window["line"] == opening.LINES[4] and window["offset"] == f"{SOURCE:06X}"
          and window["original_bytes"] == SIZE and study["default"] == "Sarah"
          and len(shared) == 2 and [fit.width(t) for t in shared[0]] == [101,114]
          and len(shared[1]) == 2 and shared[1][0] == fit.SLOT and fit.width(shared[1][1]) == 86,
          "Unexpected shared name layout")
    offset = START - move.START
    check(script[offset-8:offset+2] == b"".join(storm.REOPEN[1:])+TOKEN
          and script[offset+SIZE-1:offset+SIZE+2] == b"\x2C\x2A\x2A", "Changed name window controls")
    lead, body = map(tuple, shared)
    chars = set("".join(lead)+body[1])
    glyphs.update({c: latin.OPENING[c] for c in sorted(chars)})
    left = first.Page(lead, (*cartridge.encode_blocks(lead[0],7,glyphs), b"\x24",
                             *cartridge.encode_blocks(lead[1],8,glyphs), b"\x2C"), START)
    data = b"".join(left.tokens + storm.REOPEN)
    right = first.Page(body, (TOKEN,b"\x24",*cartridge.encode_blocks(body[1],6,glyphs),b"\x2C"), START+len(data))
    data += b"".join(right.tokens)
    check(len(data) == GROWTH+SIZE, "Unexpected name speech size")
    script = script[:offset] + data + script[offset+SIZE:]
    return script, (*pages,left,right), glyphs


def build(rom, layout, study):
    script, pages, glyphs = program(rom, layout, study)
    image,pages,report = cartridge_image(rom,study,script,pages,glyphs)
    report.update(line=opening.LINES[4],speech_bytes=SIZE+GROWTH)
    return image,pages,report


def cartridge_image(rom, study, script, pages, glyphs, upper_spans=(), final_spans=()):
    edits = relocation.event_edits(rom, opening, move.CODE, move.START, script)
    stats = add_renderer(rom, edits, study, pages, glyphs, upper_spans, final_spans)
    image, report = relocation.apply(rom, edits, move.START+len(script),event=opening.EVENT,start=move.START)
    report.update(script_bytes=len(script), **stats)
    return image, pages, report


def add_renderer(rom, edits, study, pages, glyphs, upper_spans, final_spans, combined=False, storage=False, ride=False, arrival_span=None, resumes=None):
    left,right = pages[-2:]
    # Early single-scene tests store Sarah separately from a smaller alphabet.
    masks = default_masks(study["default"], glyphs if combined else None)
    pool = relocation.banks(rom)["3A"]
    check(cartridge.LETTERS+len(masks) <= pool["end"]+pool["ff_bytes"], "Name masks outside bank")
    edits.append((cartridge.LETTERS,masks))
    routine, widths, letters = cartridge.renderer(
        rom, edits, glyphs, (first.FIRST&65535,first.PAUSE&65535),
        (storm.START&65535,(storm.START+storm.SIZE+storm.GROWTH-1)&65535),
        (left.start&65535,(right.start+2)&65535,(left.start+SIZE+GROWTH-1)&65535), upper_spans, final_spans, combined, storage, ride, arrival_span, resumes)
    return dict(glyphs=len(widths), mask_bytes=len(letters), name_bytes=len(masks), renderer_bytes=len(routine))


def verify_buffer(lines, route, frame, custom, shift=0, tail_growth=0):
    """The second stack entry must return to the newline after 4A 02."""
    actor = opening.PARTY[route][0]
    source = "player" if actor == 2 else "table"
    raw = fit.CUSTOM if custom else b"\x8C\xA8"
    expected = [f"{frame} {source} {actor:02X}",
                f"{frame} 02 FC{0xE2B9+shift:04X} {0xE327+shift+tail_growth:04X} 7ED56D {0xD56D+len(raw):04X} {raw.hex().upper()}"]
    if not custom:
        expected.extend(f"{frame+1+i//64} {0xD56E+i//64:04X} {0xFA5A00+i:06X}" for i in range(128))
    check(lines == expected, "Unexpected name source, buffer, return address or mask reads")


def ink_mask(path):
    return bytes(p == (255,255,255) for p in first.panel(path,16).getdata())


def verify_render(folder, pages, route, rows, rom, custom, *, extra_reads=(), sarah_pause=0xE21E,
                  base=24, tail_reads=(), tail_growth=0):
    shift = pages[-2].start-START
    extra = [r for page in pages[-2:] for r in first.block_reads(page,0x2A22)]
    width_pos = cartridge.FINAL_WIDTHS if tail_reads else cartridge.WIDTHS
    result = storm.verify_render(folder,pages[:3],route,rows,[*extra_reads,*extra,*tail_reads],sarah_pause,width_pos)
    lines = (folder/"name.tsv").read_text().splitlines()
    if route in move.NEIGHBORS:
        check(not lines, "Name handler active on a neighboring route")
        return result
    calls = [f for f,k,v in rows if k=="step" and v==f"FC{0xE2B7+shift:04X} 4A"]
    check(len(calls)==1, "Missing or repeated name lookup")
    verify_buffer(lines,route,calls[0],custom,shift,tail_growth)
    # Thomas's upper window determines the first available slot. The stock
    # eight-character name uses seven visible blocks and reserves one more.
    pixels = fit.ink(fit.SLOT,rom,"") if custom else pages[-1].ink("Sarah")
    for key,page,blocks,wait,second in (("lead",pages[-2],(7,8),5,7),
                                        ("name",pages[-1],(7 if custom else 2,6),7,8 if custom else 2)):
        data = (folder/f"first/{key}.bin").read_bytes()
        frame = first.verify_tiles(data,page,blocks,starts=(base,base+second),name_ink=pixels)
        pc = list(page.dispatches())[-1][0] + relocation.BUS
        check([f for f,k,v in rows if k=="step" and v==f"{pc:06X} 2C"] == [frame-wait],
              f"Wrong {key} capture timing")
        ink = ink_mask(folder/f"first/{key}.png")
        result["first/"+key] = "144x48 "+hashlib.sha256(ink).hexdigest()
    return result


def expected_pages(name, pages, start, turn, expansion):
    """Keep the observed native lookup and every buffer fetch from the paired run."""
    julian = storm.reference(name) == "julian"
    def dispatch(frame, pos, token):
        yield frame, "step", f"{relocation.BUS+pos:06X} {token[0]:02X}"
        if julian:
            yield frame, "fetch", f"{pos&65535:04X}"

    for frame,(pos,token) in enumerate(pages[3].dispatches(),start):
        yield from dispatch(frame,pos,token)
    yield turn,"confirm","A"
    pos += 1
    for wait, token in zip((2,5,8),storm.REOPEN):
        yield from dispatch(turn+wait,pos,token)
        pos += len(token)
    for frame,kind,value in expansion:
        value = {"FCE268 4A":"FCE2B7 4A", "FCE268":"FCE2B7", "E268":"E2B7"}.get(value,value)
        yield turn+9+frame-start,kind,value
    resume = turn+11+(len(fit.CUSTOM) if name=="renamed" else 2)
    for frame,(pos,token) in enumerate(list(pages[4].dispatches())[1:],resume):
        yield from dispatch(frame,pos,token)
        if pos == pages[4].start+2 and name in ("fixed","renamed"):
            yield frame,"fetch","FCE2B9"
    if julian or name in ("fixed","renamed"):
        yield turn+(43 if name=="renamed" else 40),"screen","name_token" if julian else "spoken"
    yield turn+60,"confirm","A"


def later_row(name, row):
    frame,kind,value = row
    frame += 60
    # Independently reproduced with the same two waits on clean Japanese Rev 1.
    if kind in ("selector","event","caller"):
        target = value.split()[0]
        if target == "84A" or (target == "849" and name in ("tavern-julian","tavern-sarah")):
            frame -= 1
    if kind in ("step","fetch"):
        field,sep,args = value.partition(" ")
        pos = int(field,16)
        if 0xE272 <= pos < 0xE2C3 or 0xFCE272 <= pos < 0xFCE2C3:
            value = f"{pos+GROWTH:X}"+sep+args
    return frame,kind,value


def compare_traces(name, pages, before, after):
    if not storm.delay(name):
        relocation.compare_rows(before,after)
        return {}
    def find(step):
        hits = [i for i,(_,k,v) in enumerate(before) if k=="step" and v==step]
        check(len(hits)==1, f"Wrong reference dispatch count for {step}")
        return hits[0]

    begin,back,end = map(find,("FCE268 4A","FCE26A 64","FCE272 2A"))
    start,turn = before[begin][0],before[end][0]-2
    check(begin < back < end and turn > start+16, "Bad name reference")
    expected = [(f,k,"846 FC E060 E327" if k=="event" and v=="846 FC E060 E2C3" else v)
                for f,k,v in before[:begin]]
    expected.extend(expected_pages(name,pages,start,turn,before[begin:back]))
    expected.extend(later_row(name,row) for row in before[end:])
    relocation.compare_rows(expected,after)
    return {"presses":[turn,turn+60], "pauses":[start+16,turn+(26 if name=="renamed" else 20)],
            "source":"player" if storm.CASES[name]==4 else "table", "bytes":8 if name=="renamed" else 2,
            "handoff":next(f for f,k,v in after if k=="event" and v.startswith("848 "))}


def verify_pairs(root, read_trace, pages):
    pairs = {}
    lead = ink_mask(root/"mesen-fit-julian/preview/lead.png")
    custom = first.panel(root/"mesen-fit-renamed/preview/custom.png",16)
    for name in storm.CASES:
        folder = root/("mesen-named-"+name)
        baseline = root/("mesen-storm-"+name)
        pairs[name] = compare_traces(name,pages,read_trace(baseline),read_trace(folder))
        if pairs[name]:
            # The preview's blinking arrow is in the unused third row.
            check(ink_mask(folder/"first/lead.png") == lead, f"Lead differs from preview on {name}")
            if name=="renamed":
                check(first.panel(folder/"first/name.png",16).tobytes()==custom.tobytes(),
                      "Player name differs from preview")
    return pairs
