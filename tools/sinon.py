"""Japanese Rev 1 event 84A. Keep the two entrances to Julian's request separate."""
import json
import struct

from . import event, opening, sfc, tavern
from .event import Instruction
from .remaster import check

START, END = 0x3C192C, 0x3C1B63
# The two addresses and shared suffix at 59720 are distinct instructions.
LINES = (59681, 59695, 59701, 59720, 59720, 59720, 59783, 59793, 59803, 59818,
         59844, 59864, 59872, 59891)
SPEC = event.Event(0x84A, START, END, opening.BASE, 0x3C0092,
                   "b4c4afb47b566dbc2e4736700657d1f96f7426456b58d7db837dc243be8558e4", LINES)
FORMS = {**opening.FORMS, "large_window": (0x4F1D, ""), "move_window": (0x4F33, ""),
         "goto_if": (0x33, ">BBH"), "skip": (0x4E, "B")}
OPCODES = {code: (name, fmt) for name,(code,fmt) in FORMS.items()}
# Local readings supported by the Japanese remaster and the two captured windows.
# Leave the general matcher and its conclusions about other events unchanged.
LOCAL = {b"\x22\xd8": "港", b"\x22\xd6": "頃"}
PLACES = {f"*place ${n:02X}": bytes((0x3B,n)) for n in (0x19,0x09,0x08)}


def alphabet(mapping):
    check(all(mapping.get(k,v) == v for k,v in LOCAL.items()), "Conflicting Sinon glyph")
    return {**mapping, **LOCAL}


def decode(data, mapping):
    glyphs = alphabet(mapping)
    pos = 0
    result = []

    def take(n):
        nonlocal pos
        check(pos+n <= len(data), f"Truncated Sinon instruction at {START+pos:06X}")
        pos += n
        return data[pos-n:pos]

    def text(code):
        return opening.text_start(code) or code in (0x2C, 0x3B)

    while pos < len(data):
        start = pos
        if text(data[pos]):
            tokens = []
            while pos < len(data) and text(data[pos]):
                # A relative skip also enters the middle of the literal Tom path.
                if pos != start and START+pos == tavern.TAIL:
                    break
                code = take(1)[0]
                if code in (0x24,0x2C):
                    tokens.append("*newline" if code == 0x24 else "*pause")
                elif code in (0x3B,0x4A):
                    kind = "place" if code == 0x3B else "NPCname"
                    tokens.append(f"*{kind} ${take(1)[0]:02X}")
                else:
                    key = bytes([code]) + (take(1) if code <= 0x23 else b"")
                    check(key in glyphs, f"Unknown Sinon glyph {key.hex()}")
                    tokens.append(glyphs[key])
            ins = Instruction("speech", tuple(tokens))
        else:
            code = take(1)[0]
            if code == 0x4F:
                code = 0x4F00 + take(1)[0]
            if code == 0x48:
                register, count = take(2)
                check(count > 0, "Empty Sinon work buffer")
                ins = Instruction("fill", (register,*take(count)))
            else:
                check(code in OPCODES, f"Unknown Sinon opcode {code:02X}")
                op, fmt = OPCODES[code]
                # The Thomas test gates a short skip. The two kitchen tests
                # instead carry a big-endian event number in the command.
                if code == 0x33 and data[pos+2:pos+3] == b"\x4e":
                    op, fmt = "if_flag", "BB"
                ins = Instruction(op, struct.unpack(fmt, take(struct.calcsize(fmt))))
        result.append(ins)
    return result


def encode_one(ins, inverse):
    if ins.op == "fill":
        return opening.encode_one(ins, inverse)
    if ins.op == "speech":
        inverse = {**inverse, **PLACES}
    return event.encode_one(ins, inverse, FORMS)


def assemble(program, mapping):
    data, layout = SPEC.assemble(program, alphabet(mapping), encode_one)
    branches = [(pos,ins.op,ins.args) for pos,_,ins in layout
                if ins.op in ("skip","if_flag","goto_if","goto")]
    check(branches == [
        (0x3C19AF,"if_flag",(0x33,0xCC)), (0x3C19B2,"skip",(2,)),
        (0x3C19B4,"skip",(4,)), (0x3C19B8,"skip",(2,)),
        (0x3C1A6D,"goto_if",(0x32,0xCC,0x84B)), (0x3C1A72,"goto_if",(0x33,0xCC,0x84B)),
        (0x3C1B60,"goto",(0x84C,))], "Changed Sinon branches")
    return data, layout


def references(db, mapping):
    """Derive the expected SFC tokens from both columns of the Steam source."""
    rows = db.execute("""SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 59681 AND 59891""")
    cells = {n:(json.loads(ja),json.loads(en)) for n,ja,en in rows}
    expected = {}
    for n in dict.fromkeys(LINES):
        ja, en = cells[n]
        if n == tavern.LINE:
            variants = list(tavern.variants(ja,en,mapping))
            plain, named = (next(v[1] for v in variants if v[0] == h) for h in ("julian","thomas"))
            expected[n] = (tuple(named[:1]), tuple(plain[:2]), tuple(plain[2:]))
            continue
        jp, eng = sfc.symbols(ja), sfc.symbols(en)
        controls = lambda seq: [t for t in seq if t.startswith("*") and t != "*newline"]
        # Steam drops Loanne and Julian's name, and splits Julian's invitation
        # over one extra pause. Keep the SFC variables and pause counts explicit.
        if n == 59872:
            check(controls(jp) == ["*place $08","*pause","*pause"]
                  and controls(eng) == ["*pause"]*3, "Review invitation variables or pauses")
            check(jp.pop(0) == "*newline", "Expected Steam continuation break")
        elif n == 59891:
            check(controls(jp) == ["*pause","*NPCname $00","*pause","*pause"]
                  and controls(eng) == ["*pause"]*3, "Review Ellen's reply")
            check(ja[9].startswith("*newline;"), "Review additional Steam wrap")
            jp = sfc.symbols(ja[:9]+ja[10:])
        else:
            check(eng and controls(jp) == controls(eng), f"Review Steam controls at {n}")
        # Two reused SFC glyphs at these specific words.
        if n == 59803:
            jp[jp.index("べ")] = "ベ"
        if n in (59872,59891):
            jp[jp.index("一")] = "ー"
        expected[n] = (tuple(jp),)
    return [tokens for group in expected.values() for tokens in group]


def save(db, rom, mapping):
    SPEC.boundaries(rom)
    raw = rom[START:END]
    data, layout = assemble(decode(raw,mapping), mapping)
    check(data == raw, "Sinon round trip failed")
    tokens = references(db, mapping)
    check(len(tokens) == len(LINES), "Wrong Sinon fragment count")
    refs = iter(zip(LINES, tokens))
    for offset, size, ins in layout:
        line = None
        if ins.op == "speech":
            pair = next(refs, None)
            check(pair and ins.args == pair[1], f"Sinon text mismatch at {offset:06X} for {pair and pair[0]}")
            line = pair[0]
        db.execute("INSERT INTO event_instructions VALUES (?,?,?,?,?,?)",
                   (SPEC.number, offset, size, ins.op, json.dumps(ins.args,ensure_ascii=False), line))
    check(next(refs,None) is None, "Missing Sinon text")
    reassemble(db,rom)
    return START, data


def reassemble(db, rom):
    return SPEC.reassemble(db, rom, assemble)

# These are entered through the game's naming screen by the existing replays.
CUSTOM_JULIAN = bytes.fromhex("A6A982AE82838485")
RENAMED = {1: bytes.fromhex("85ABAE8283848586"), 3: bytes.fromhex("95E5A08E82838485")}


def expected_steps(rom, layout, actor, keep=False, custom_sarah=False, custom_julian=False):
    """Follow short skips and flag transfers, expanding each nested RAM read."""
    program = {p:(size,ins) for p,size,ins in layout}
    pos = START
    while pos < END:
        size, ins = program[pos]
        after = pos + size
        if ins.op == "speech":
            while pos < after:
                code = rom[pos]
                yield f"{pos+0xC00000:06X} {code:02X}"
                if code in (0x3B,0x4A):
                    slot = rom[pos+1]
                    if code == 0x4A:
                        player = slot == actor
                        yield "player" if player else "table"
                        start = 0x3D1480 + slot*8
                        name = rom[start:start+8].rstrip(b"P")
                        if player and not keep:
                            if slot==0 and custom_julian:
                                name = CUSTOM_JULIAN
                            elif slot==2 and custom_sarah:
                                from .opening_fit import CUSTOM
                                name = CUSTOM
                            else:
                                name = RENAMED.get(slot,name)
                    else:
                        start = 0x3D1DC0 + slot*10
                        name = rom[start:start+10].rstrip(b"P")
                    for i,value in enumerate(name):
                        yield f"{0x7ED56D+i:06X} {value:02X}"
                if code == 0x2C:
                    yield f"capture {pos & 0xFFFF:04X}"
                pos += 2 if 0x20 <= code <= 0x23 or code in (0x3B,0x4A) else 1
            check(pos == after, "Split Sinon text token")
            continue
        yield f"{pos+0xC00000:06X} {rom[pos]:02X}"
        if pos == 0x3C1A63:
            yield "capture 1A63"
        if ins.op == "skip":
            after += ins.args[0]
        elif ins.op == "if_flag" and ins.args[0] != 0x30+actor:
            after += program[after][0]
        elif ins.op == "goto" or (ins.op == "goto_if" and ins.args[0] == 0x30+actor):
            return
        pos = after


def verify_trace(rows, rom, layout, hero, scene=None, keep=False, custom_sarah=False, custom_julian=False):
    """Check dispatch order, sources, bytes and the time of each screen."""
    expected = list(expected_steps(rom,layout,tavern.ROUTES[hero][1],keep,custom_sarah,custom_julian))
    if scene:
        expected = list(scene.translate_steps(expected))
    check(len(rows) == len(expected), f"Wrong Sinon trace length for {hero}")
    shots = {}
    for i, (row,want) in enumerate(zip(rows,expected)):
        tick, *fields = row.split()
        value = " ".join(fields[:2])
        check(want == value, f"{hero} Sinon entry {i} expected {want}, got {value}")
        if fields[0] == "capture":
            check(int(tick) == int(rows[i-1].split()[0])+6 < int(rows[i+1].split()[0]),
                  f"Late Sinon capture {fields[1]}")
            shots[fields[1]] = int(tick)
    return shots
