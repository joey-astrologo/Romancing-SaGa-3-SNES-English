"""Reader and writer for Japanese Rev 1 event 846, without opaque byte runs."""
import struct

from . import event, sfc
from .event import Instruction
from .remaster import check

EVENT = 0x846
START, END = 0x3C1399, 0x3C1564
BASE, POINTERS = 0x3C0800, 0x3C008A
DIGEST = "8bc4faab4ae5d9678d75700edb9ad48cd72cabab75c7c079417a3ecf83a6a832"
# Fixed forms used by this event. The word in set_word is little endian,
# while the event destination is big endian. 4F selects a second dispatch table.
FORMS = {
    "map": (0x11, "B"), "action": (0x17, "B"), "sound": (0x1E, "B"),
    "player_window": (0x28, ""), "other_window": (0x29, ""), "close": (0x2A, ""),
    "wait": (0x2B, "B"), "goto": (0x32, ">H"), "if_flag": (0x33, "BB"),
    "position_window": (0x3C, "BBB"), "set_byte": (0x40, "BB"), "set_word": (0x41, "<BH"),
    "speaker": (0x4B, "B"), "medium_window": (0x4D, ""), "skip_join": (0x4E, "B"),
    "fade_in": (0x4F0C, ""), "fade_out": (0x4F0D, ""), "tail": (0x4F30, "BB"),
    "formation": (0x4F31, "6B"), "flash": (0x4F37, ""), "write_indirect": (0x4F45, "BB"),
}
OPCODES = {code: (name, fmt) for name, (code, fmt) in FORMS.items()}
LINES = (59172, 59200, 59209, 59222, 59231, 59246, 59256)


SPEC = event.Event(EVENT, START, END, BASE, POINTERS, DIGEST, LINES)
boundaries = SPEC.boundaries


def text_start(code):
    return code >= 0x50 or 0x20 <= code <= 0x24 or code == 0x4A


def decode(data, mapping):
    """Scan sequentially. Neither match locations nor a trace determines instruction widths."""
    result = []
    pos = 0

    def take(n):
        nonlocal pos
        check(pos+n <= len(data), f"Truncated instruction at {START+pos:06X}")
        chunk = data[pos:pos+n]
        pos += n
        return chunk

    while pos < len(data):
        start = pos
        if text_start(data[pos]):
            symbols = []
            while True:
                code = take(1)[0]
                if code == 0x2C:
                    symbols.append("*pause")
                    break
                if code == 0x24:
                    symbols.append("*newline")
                elif code == 0x4A:
                    symbols.append(f"*NPCname ${take(1)[0]:02X}")
                else:
                    check(text_start(code), f"Missing pause before {START+pos-1:06X}")
                    token = bytes([code]) + (take(1) if code <= 0x23 else b"")
                    check(token in mapping, f"Unknown glyph at {START+pos-len(token):06X}")
                    symbols.append(mapping[token])
            instruction = Instruction("speech", tuple(symbols))
        else:
            code = take(1)[0]
            if code == 0x4F:
                code = 0x4F00 + take(1)[0]
            if code == 0x48:
                register, count = take(2)
                check(count > 0, "Unsupported zero-length work buffer")
                instruction = Instruction("fill", (register, *take(count)))
            else:
                check(code in OPCODES, f"Unknown opcode {code:02X} at {START+start:06X}")
                op, fmt = OPCODES[code]
                instruction = Instruction(op, struct.unpack(fmt, take(struct.calcsize(fmt))))
        result.append(instruction)
    validate(result)
    return result


def validate(program):
    # Each flag gates the next two commands through a two-byte skip. Do not
    # treat the skip as an event ID or count its argument as an opcode.
    join_size = sum(1 + struct.calcsize(FORMS[op][1]) for op in ("set_byte", "action"))
    for actor in range(4):
        group = [Instruction("if_flag", (0x30+actor, 0xCC)), Instruction("skip_join", (join_size,)),
                 Instruction("set_byte", (0, actor)), Instruction("action", (0x26,))]
        check(list(program[actor*4:actor*4+4]) == group, f"Invalid join branch for actor {actor}")
    check(not any(i.op in ("if_flag","skip_join","goto") for i in program[16:-1]),
          "Unexpected opening branch")
    check(program[-1] == Instruction("goto", (0x848,)), "Expected final transfer to 848")
    speeches = [i.args for i in program if i.op == "speech"]
    check(len(speeches) == len(LINES), "Expected seven opening windows")
    for index, tokens in enumerate(speeches):
        check(tokens and tokens[-1] == "*pause" and tokens.count("*pause") == 1, "Invalid speech pause")
        names = [s for s in tokens if sfc.NPC.fullmatch(s)]
        check(names == (["*NPCname $02"] if index == 4 else []), "Unexpected Sarah name command")


def encode_one(instruction, inverse):
    op, args = instruction.op, instruction.args
    if op == "fill":
        check(2 <= len(args) <= 256, "Invalid fill length")
        return bytes([0x48, args[0], len(args)-1, *args[1:]])
    return event.encode_one(instruction, inverse, FORMS)


def assemble(program, mapping):
    validate(program)
    return SPEC.assemble(program, mapping, encode_one)


def save(db, rom, mapping):
    return SPEC.save(db, rom, mapping, decode, assemble)


def reassemble(db, rom):
    return SPEC.reassemble(db, rom, assemble)


# Roster index -> actor ID and the two story flag bytes after the join commands.
PARTY = {0: (0, "CAAA"), 1: (3, "AAAC"), 4: (2, "AACA"), 5: (1, "ACAA")}


def expected_steps(rom, layout, route, renamed, short):
    actor, flags = PARTY[route]
    name = bytes.fromhex("8CA88283848586AD") if renamed else rom[0x3D1490:0x3D1498].rstrip(b"P")
    work = bytearray(4)
    pc = 0
    while pc < len(layout):
        offset, size, ins = layout[pc]
        op, args = ins.op, ins.args
        if op == "speech":
            address = offset
            for symbol in args:
                code = rom[address]
                yield f"{address+0xC00000:06X} {code:02X}"
                if symbol == "*NPCname $02":
                    for index, value in enumerate(name):
                        yield f"{0x7ED56D+index:06X} {value:02X}"
                address += 2 if 0x20 <= code <= 0x23 or code == 0x4A else 1
            check(address == offset+size, "Speech boundary changed")
        else:
            step = f"{offset+0xC00000:06X} {rom[offset]:02X}"
            if op == "action":
                length = {0x26: 1, 0x20: 3, 0x2E: 4}[args[0]]
                step += " " + work[:length].hex().upper()
            elif op == "map":
                step += f" {actor:02X} {flags} 0A010203040005"
            yield step
        if op == "map" and short:
            return
        if op == "if_flag":
            # A matching flag dispatches 4E. Otherwise skip both bytes of 4E.
            pc += 1 if args[0] == 0x30 + actor else 2
        elif op == "skip_join":
            pc += 3
        else:
            if op in ("fill", "set_byte", "set_word"):
                data = struct.pack("<H", args[1]) if op == "set_word" else bytes(args[1:])
                work[args[0]:args[0]+len(data)] = data
            pc += 1
    yield "FC1562 848"


def verify_steps(rows, rom, layout, route, renamed, short):
    """Check every dispatch in 846, including the temporary RAM substream."""
    steps = []
    active = False
    for _, kind, value in rows:
        if kind == "event":
            if active:
                check(value.split()[0] == "848", "Opening did not transfer to 848")
            active = value.split()[0] == "846"
        if kind == "step":
            check(active, "Opening dispatch outside event 846")
            steps.append(value)
    if route in PARTY:
        check(active == short, "Wrong opening termination")
        expected = list(expected_steps(rom, layout, route, renamed, short))
        for index, (actual, wanted) in enumerate(zip(steps, expected)):
            check(actual == wanted, f"846 step {index} expected {wanted}, saw {actual}")
        check(len(steps) == len(expected), f"846 expected {len(expected)} steps, saw {len(steps)}")
    else:
        check(not steps, "Unexpected opening steps")
