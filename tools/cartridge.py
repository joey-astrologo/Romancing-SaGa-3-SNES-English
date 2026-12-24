"""Build a temporary Japanese Rev 1 cartridge with an English event 401."""
from pathlib import Path
import struct
import subprocess
import tempfile

from . import font, latin, relocation, room
from .event import Instruction
from .remaster import check

HOOK = 0x3F1FF7
CODE = 0x3A58E0
NAME_CODE = 0x3A5880
COMBINED_CODE = 0x3A5AC0
EXCHANGE_CODE = 0x3A5B10
TRIAL_CODE = 0x3A5C80
TRIAL_MASKS = 0x2DD000
FONT_SLOTS = 128
WIDTHS = 0x3A59E0
FINAL_WIDTHS = 0x3A5A80
LETTERS = 0x3A5A00
STORM_LETTERS = 0x3CE400
ALPHABET = tuple(latin.GLYPHS)


def span_table(start,limit,spans):
    """Encode sorted FC marker ranges as post-fetch cursor comparisons."""
    check(0xFC0000<=start<limit<0xFD0000 and spans,"Invalid FC script")
    check(len(spans)<=8192 and limit+4*len(spans)<=0xFD0000,"Span table exceeds signed index or bank")
    previous = start
    data = bytearray()
    for first,stop in spans:
        check(previous<=first<stop<=limit,"Invalid or overlapping text span")
        data.extend(struct.pack("<HH",(first&65535)+1,(stop&65535)+1))
        previous = stop
    return bytes(data)


def assemble(opening_span=None, storm_span=None, name_span=None, upper_spans=(), final_spans=(), combined=False, storage=False, ride=False, arrival_span=None, resumes=None, *, batch_event=None, script_ranges=None):
    source = Path(__file__).resolve().parents[1]/"asm"/"room.asm"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\nroom.o\n")
        flags = []
        if script_ranges is not None:
            check(batch_event is None and not any((opening_span,storm_span,name_span,upper_spans,
                                                  final_spans,combined,storage,ride,arrival_span,resumes)),
                  "Address ranges require a separate trial")
            start,limit,spans = script_ranges
            table = span_table(start,limit,spans)
            flags.extend(["-D",f"SpanTable={limit}","-D",f"SpanLimit={limit&65535}",
                          "-D",f"LastSpan={len(table)-4}","-D",f"Letters={relocation.BUS+TRIAL_MASKS}"])
        if opening_span:
            first, pause = opening_span
            flags = ["-D", f"OpeningStart={first}", "-D", f"OpeningPause={pause}"]
        if batch_event is not None:
            check(opening_span and not storm_span and not combined and 0<=batch_event<3072,
                  "Invalid single-event batch trial")
            flags.extend(["-D",f"BatchEvent={batch_event}","-D",f"Letters={relocation.BUS+TRIAL_MASKS}"])
        if storm_span:
            check(opening_span and pause < storm_span[0] < storm_span[1] < 65535, "Bad storm span")
            flags.extend(["-D", f"StormStart={storm_span[0]}", "-D", f"StormPause={storm_span[1]}"])
        if name_span:
            start, resume, pause = name_span
            check(storm_span and storm_span[1] < start < resume < pause < 65535, "Bad name span")
            flags.extend(["-D", f"NameStart={start}", "-D", f"NameResume={resume}", "-D", f"NamePause={pause}"])
        if upper_spans:
            check(name_span and len(upper_spans)==2 and
                  storm_span[1] < upper_spans[0][0] < upper_spans[0][1] <
                  upper_spans[1][0] < upper_spans[1][1] < name_span[0], "Bad upper spans")
            for speaker,(begin,end) in zip(("Sarah","Thomas"),upper_spans):
                flags.extend(["-D", f"{speaker}Start={begin}", "-D", f"{speaker}Pause={end}"])
        if final_spans:
            check(upper_spans and len(final_spans)==2 and
                  name_span[2] < final_spans[0][0] < final_spans[0][1] <
                  final_spans[1][0] < final_spans[1][1] < 65535, "Bad final spans")
            flags.extend(["-D", f"Widths={relocation.BUS+FINAL_WIDTHS}"])
            for speaker,(begin,end) in zip(("Laughter","Rain"),final_spans):
                flags.extend(["-D", f"{speaker}Start={begin}", "-D", f"{speaker}Pause={end}"])
        if combined:
            check(final_spans, "Combined renderer requires all speeches")
            code = EXCHANGE_CODE if resumes else TRIAL_CODE if storage else COMBINED_CODE
            flags.extend(["-D", f"Combined={code & 65535}"])
        if ride:
            check(storage and combined, "Horse event requires the integrated font")
            flags.extend(["-D", "Ride=1"])
        if arrival_span:
            first, last = arrival_span
            check(ride and final_spans[-1][1] < first < last < 65535, "Bad arrival span")
            flags.extend(["-D", f"ArrivalStart={first}", "-D", f"ArrivalEnd={last}"])
        if resumes:
            check(arrival_span and first < resumes[0]&65535 < resumes[1]&65535 < last,"Wrong name resumes")
            check(len(resumes) in (2,3,6,8),"Wrong name count")
            if len(resumes)>=6:
                check(all(a<b for a,b in zip(resumes,resumes[1:])) and resumes[-1]&65535<last,
                      "Wrong ship returns")
                for key,address in zip(("ShipEllen","Yarmouth","Myules","Loanne","Julian"),resumes[3:]):
                    flags.extend(["-D",f"{key}Resume={address&65535}"])
            if len(resumes)>=3:
                check(resumes[1]<resumes[2] and resumes[2]&65535<last,"Wrong kitchen resume")
                flags.extend(["-D", f"KitchenResume={resumes[2]&65535}"])
            flags.extend(["-D", f"TomResume={resumes[0]&65535}", "-D", f"EllenResume={resumes[1]&65535}"])
        if storage:
            check(combined, "Storage trial requires combined cartridge")
            flags.extend(["-D", f"Letters={relocation.BUS+TRIAL_MASKS}"])
        subprocess.run(["wla-65816", *flags, "-o", "room.o", source], cwd=tmp, check=True)
        subprocess.run(["wlalink", "-b", "link", "room.bin"], cwd=tmp, check=True)
        return (path/"room.bin").read_bytes()


def alphabet(glyphs=latin.GLYPHS):
    widths = bytearray()
    masks = bytearray()
    for char in glyphs:
        ink, advance = latin.letter(char, glyphs)
        widths.append(advance)
        ink = {(x+1,y) for x,y in ink}
        mask = ink | {(x+dx,y+dy) for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}
        for y in range(16):
            for layer in (mask,ink):
                bits = sum(0x8000 >> x for x,row in layer if y == row)
                masks.extend(struct.pack("<H",bits))
    return bytes(widths), bytes(masks)


def encode(text):
    yield from encode_blocks(text, font.PREVIEW_BLOCKS, latin.GLYPHS)


def encode_blocks(text, blocks, glyphs, *, limit=font.SLOTS):
    """Mark each block and repeat a straddling letter at a negative offset."""
    check(1 <= blocks <= limit <= 14 and len(glyphs) <= 128, "Invalid block layout")
    alphabet = tuple(glyphs)
    positions = []
    x = 0
    for char in text:
        _, advance = latin.letter(char, glyphs)
        positions.append((x, x+advance, 0x80 + alphabet.index(char)))
        x += advance
    check(x+1 <= blocks*16, "English width overflow")
    for start in range(0, blocks*16, 16):
        group = [(pos,code) for pos,last,code in positions if pos < start+16 and last >= start]
        check(group and start-15 <= group[0][0] <= start, "Bad English block")
        yield bytes([0x50+start-group[0][0], *(code for _,code in group)])


def program(layout, lines, glyphs=latin.GLYPHS):
    """Use the decoded Japanese commands with three compiled English runs."""
    room.validate([ins for _,_,ins in layout])
    # The one-line English prompt prints five frames faster. The game's
    # 2B 01 wait brings the pause back to the same input frame.
    controls = ((b"\x2b\x01", b"\x2c", b"\x24"), (b"\x24",), ())
    check(len(lines) == len(controls), "Wrong number of room lines")
    texts = iter(zip(lines,controls))
    data = bytearray()
    records = []
    for _,_,ins in layout:
        if ins.op == "speech":
            (text,_,_), tail = next(texts)
            ins = Instruction("latin", (*encode_blocks(text, font.PREVIEW_BLOCKS, glyphs), *tail))
            raw = b"".join(ins.args)
        else:
            raw = room.encode_one(ins, {})
        records.append((relocation.START+len(data),len(raw),ins))
        data.extend(raw)
    return bytes(data), records


def renderer(rom, planned, glyphs=latin.GLYPHS, opening_span=None, storm_span=None, name_span=None, upper_spans=(), final_spans=(), combined=False, storage=False, ride=False, arrival_span=None, resumes=None):
    check(rom[HOOK:HOOK+5] == bytes.fromhex("C2 20 9C 3F D3"), "Unexpected font entry")
    code = EXCHANGE_CODE if resumes else TRIAL_CODE if storage else COMBINED_CODE if combined else NAME_CODE if name_span else CODE
    routine = assemble(opening_span, storm_span, name_span, upper_spans, final_spans, combined, storage, ride, arrival_span, resumes)
    widths, masks = alphabet(glyphs)
    pools = relocation.banks(rom)
    code_pool = pools["3A"]
    letters = STORM_LETTERS if storm_span else LETTERS
    mask_pool = pools[f"{letters>>16:02X}"]
    width_pos = FINAL_WIDTHS if final_spans else WIDTHS
    limit = code_pool["end"]+code_pool["ff_bytes"]
    # The full opening keeps the name masks at FA:5A00 and moves widths
    # after them. The last word read needs a spare byte beyond the table.
    if final_spans:
        check(LETTERS+128 <= width_pos and width_pos+len(widths)+1 <= limit,
              "Final width table overlap")
    else:
        check(width_pos+len(widths) <= LETTERS <= limit, "English cartridge overlap")
    if combined:
        check(width_pos+len(widths)+1 <= code, "Combined renderer and width table overlap")
    if storage:
        letters = TRIAL_MASKS
        size = FONT_SLOTS*64
        check(len(widths) <= FONT_SLOTS and width_pos+FONT_SLOTS+1 <= code
              and 0x2DC3C0 <= letters and letters+size <= 0x2E0000
              and rom[letters:letters+size] == b"\xff"*size, "Unsafe storage trial placement")
        mask_pool = dict(end=letters, ff_bytes=size)
    check(code_pool["end"] <= code and code+len(routine) <= (limit if combined else min(width_pos,LETTERS))
          and mask_pool["end"] <= letters and letters+len(masks) <= mask_pool["end"]+mask_pool["ff_bytes"]
          and all(pos+len(data) <= letters or letters+len(masks) <= pos for pos,data in planned),
          "English cartridge overlap")
    jump = b"\x5c" + (relocation.BUS+code).to_bytes(3,"little") + b"\xea"
    planned.extend([(HOOK,jump), (code,routine), (width_pos,widths), (letters,masks)])
    return routine, widths, masks


def build(rom, layout, lines):
    script, records = program(layout,lines)
    end = relocation.START + len(script)
    planned = relocation.edits(rom, script)
    check(end <= CODE, "English script overlaps renderer")
    routine, widths, masks = renderer(rom, planned)
    image, report = relocation.apply(rom, planned, end)
    report.update(script_bytes=len(script), glyphs=len(widths), mask_bytes=len(masks),
                  renderer_bytes=len(routine), widths=[w for _,w,_ in lines])
    return image, records, report


def verify_render(folder, records, lines, label, width_pos=WIDTHS):
    """Compare cartridge reads with the compiled script and the independent tile model."""
    check(not (folder/"latin.bin").exists(), "Preview data in cartridge test")
    expected = []
    if label in ("wait","prepare"):
        for pos, _, ins in records:
            if ins.op != "latin":
                continue
            for token in ins.args[:font.PREVIEW_BLOCKS]:
                row, col = divmod(len(expected), font.PREVIEW_BLOCKS)
                # LDA reads a word, then the compositor masks off the high byte.
                refs = [relocation.BUS+width_pos+code-0x80+j for code in token[1:] for j in (0,1)]
                expected.append([pos%65536+1,token[0],row*256+col,font.MAP+64*row+2*col,*refs])
                pos += len(token)
        menu = [(index*font.PREVIEW_BLOCKS,data) for index,(_,_,data) in enumerate(lines)]
        font.verify_snapshot((folder/"prompt.bin").read_bytes(),menu[:1],None,folder/"prompt.png")
        font.verify_snapshot((folder/"original.bin").read_bytes(),menu,0)
        font.verify_snapshot((folder/"options.bin").read_bytes(),menu,int(label=="prepare"),folder/"options.png")
    trace = [[int(n,16) for n in row.split()] for row in (folder/"english.tsv").read_text().splitlines()]
    check(trace == expected, "Wrong English font reads or block placement")


def compare_traces(reference, trial):
    """Match gameplay and input frames while allowing the English text to reflow."""
    def milestones(rows, english):
        result = []
        for frame, kind, value in rows:
            if kind == "selector":
                continue
            if kind == "event" and value.startswith("401 "):
                value = "401"  # Exact bounds are checked by verify_trace.
            elif kind == "fetch":
                # Milestones outside the variable-length lettering.
                checkpoints = ({"FA5881":"pause","FA5882":"resume","FA58D1":"close"} if english else
                               {"FB08DC":"pause","FB08DD":"resume","FB08F4":"close"})
                if value in checkpoints:
                    result.append((frame,checkpoints[value],"401"))
                continue
            elif kind == "menu":
                # English avoids a scroll but draws eight blocks for each answer.
                index = int(value.split()[-1])
                times = (9184,9194,9203) if english else (9184,9195,9202)
                check(index in range(3) and frame == times[index], "Menu timing changed")
                continue
            elif kind in ("gate","choice","transfer","inline"):
                value = value.partition(" ")[2]
            result.append((frame,kind,value))
        return result
    before, after = milestones(reference,False), milestones(trial,True)
    check(before == after, "English gameplay or timing changed")


def verify_selector(rows):
    events = [(f,v.split()[0]) for f,k,v in rows if k=="event"]
    check(events and [(f,v) for f,k,v in rows if k=="selector"] == events,
          "English selector and event disagree")
    return [row for row in rows if row[1] != "selector"]
