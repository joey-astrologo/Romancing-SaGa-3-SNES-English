"""Katarina's room entry and choice, Japanese Rev 1 event 401."""
import struct

from . import event, sfc
from .event import Instruction
from .remaster import check

EVENT = 0x401
START, END = 0x3B08B4, 0x3B08FA
BASE, POINTERS = 0x3B0800, 0x3B0000
DIGEST = "40b1b7465dd5aa35f4608ad74857ce3c57c312624ec173431c8952768a50a3dc"
LINES = (62400, 62406, 62408)
SPEC = event.Event(EVENT, START, END, BASE, POINTERS, DIGEST, LINES)
FORMS = {
    "local_map": (0x10, "B"), "if_flag": (0x33, "BB"), "skip": (0x4E, "B"),
    "speaker": (0x4B, "B"), "medium_window": (0x4D, ""), "change_tail": (0x4F24, ""),
    "player_window": (0x28, ""), "select": (0x25, ""), "option": (0x26, ""),
    "end_select": (0x27, ""), "close": (0x2A, ""), "dispatch": (0x2F, ""),
    # Only the first end executes. Preserve the second end in the two-byte slot.
    "inline_end": (0x2E2E, ""),
}
OPCODES = {code: (name, fmt) for name, (code, fmt) in FORMS.items()}
CONTROLS = {0x24: "*newline", 0x2C: "*pause"}


def decode(data, mapping):
    program = []
    pos = options = targets = 0

    def take(n):
        nonlocal pos
        check(pos+n <= len(data), f"Truncated room instruction at {START+pos:06X}")
        chunk = data[pos:pos+n]
        pos += n
        return chunk

    while pos < len(data):
        start = pos
        if targets and data[pos] < 0x0C:
            # Only a pending destination can be a bare big-endian event ID.
            ins = Instruction("target_event", (int.from_bytes(take(2), "big"),))
        elif data[pos] >= 0x50 or 0x20 <= data[pos] <= 0x23:
            tokens = []
            while pos < len(data):
                code = data[pos]
                if code in CONTROLS:
                    tokens.append(CONTROLS[code])
                    pos += 1
                elif code >= 0x50 or 0x20 <= code <= 0x23:
                    raw = take(2 if code <= 0x23 else 1)
                    check(raw in mapping, f"Unknown glyph at {START+pos-len(raw):06X}")
                    tokens.append(mapping[raw])
                else:
                    break
            ins = Instruction("speech", tuple(tokens))
        else:
            code = take(1)[0]
            if code in (0x4F, 0x2E):
                code = (code << 8) | take(1)[0]
            check(code in OPCODES, f"Unknown room opcode {code:02X} at {START+start:06X}")
            op, fmt = OPCODES[code]
            ins = Instruction(op, struct.unpack(fmt, take(struct.calcsize(fmt))))
        if targets:
            check(ins.op in ("target_event", "skip", "inline_end") and pos-start == 2,
                  "Invalid two-byte destination")
            targets -= 1
        elif ins.op == "if_flag":
            targets = 1
        elif ins.op == "option":
            options += 1
        elif ins.op == "dispatch":
            targets = options
        program.append(ins)
    check(not targets, "Missing room destination")
    validate(program)
    return program


def validate(program):
    # These two relative skips must each cross exactly one inline end slot.
    gates = [
        Instruction("local_map", (1,)),
        Instruction("if_flag", (0x81, 0x11)), Instruction("target_event", (0x842,)),
        Instruction("if_flag", (0x37, 0xCC)), Instruction("skip", (2,)), Instruction("inline_end"),
        Instruction("if_flag", (0x81, 0x22)), Instruction("skip", (2,)), Instruction("inline_end"),
    ]
    check(program[:len(gates)] == gates, "Invalid room gates")
    menu = ("speaker", "medium_window", "change_tail", "player_window", "speech",
            "select", "option", "speech", "option", "speech", "end_select", "close", "dispatch")
    check(tuple(ins.op for ins in program[len(gates):-2]) == menu, "Invalid room menu")
    check(program[-2:] == [Instruction("target_event", (0x40D,)), Instruction("inline_end")],
          "Wrong room destinations")
    for ins, expected in zip((i for i in program if i.op == "speech"),
                             (("*newline", "*pause", "*newline"), ("*newline",), ())):
        controls = tuple(symbol for symbol in ins.args if symbol.startswith("*"))
        check(controls == expected and len(ins.args) > len(controls), "Invalid room text controls")
        if expected:
            check(ins.args[-1] == "*newline", "Missing trailing newline")
    prompt = program[len(gates)+4].args
    check(prompt[-2:] == ("*pause", "*newline"), "Invalid prompt pause")


def encode_one(ins, inverse):
    if ins.op == "target_event":
        check(len(ins.args) == 1 and 0 <= ins.args[0] < 0xC00, "Invalid event destination")
        return ins.args[0].to_bytes(2, "big")
    return event.encode_one(ins, inverse, FORMS)


def assemble(program, mapping):
    validate(program)
    return SPEC.assemble(program, mapping, encode_one)


def save(db, rom, mapping):
    return SPEC.save(db, rom, mapping, decode, assemble)


def reassemble(db, rom):
    return SPEC.reassemble(db, rom, assemble)


CASES = {
    "wait": (7, 9800, ("prompt", "options", "outcome")),
    "prepare": (7, 9460, ("prompt", "options", "outcome")),
    "blocked-actor": (7, 9240, ("returned",)),
    "blocked-story": (7, 9240, ("returned",)),
}
FIXTURES = {"blocked-actor": "F485 FC FA", "blocked-story": "F4AA 02 03"}
EXTRA = {"transfer", "inline", "menu"}


def visit(rom, layout, story, actor, selection, fixture=None):
    """Follow one entry through decoded gates, menu and two-byte targets."""
    records = {addr: (size, ins) for addr, size, ins in layout}
    pc = layout[0][0]
    count = 0
    yield "event", "401"
    while pc in records:
        size, ins = records[pc]
        op, args = ins.op, ins.args
        address = f"{pc+0xC00000:06X}"
        if op == "target_event":
            yield "transfer", f"{address} {args[0]:03X}"
            yield "event", f"{args[0]:03X}"
            return
        if op in ("speech", "latin"):
            tokens = args if op == "latin" else sfc.tokenize(rom[pc:pc+size])
            for token in tokens:
                check(rom.startswith(token,pc), "Wrong room text bytes")
                yield "fetch", f"{pc+0xC00000:06X}"
                if token == b"\x2c":
                    yield "screen", "prompt"
                pc += len(token)
            continue
        if fixture and op == "if_flag":
            yield "fixture", fixture
            fixture = None
        if op in ("option", "end_select"):
            yield "menu", f"{address[2:]} 0 {count}"
        yield "fetch", address
        pc += size
        if op == "if_flag":
            yield "gate", f"{address[2:]} {story:X} {actor:X}"
            flag, bounds = args
            value = {0x81: story, 0x37: actor}[flag]
            if not (bounds >> 4 <= value <= (bounds & 15)):
                pc += 2
        elif op == "skip":
            pc += args[0]
        elif op == "inline_end":
            yield "inline", address
            return
        elif op == "option":
            count += 1
        elif op == "end_select":
            yield "screen", "options"
        elif op == "dispatch":
            check(selection in range(count), "Unexpected room menu")
            yield "choice", f"{address[2:]} {selection} {count}"
            pc += 2 * selection
    raise ValueError(f"Room branch left the program at {pc:06X}")


def verify(label, rows, rom, layout):
    expected = list(visit(rom, layout, 1, 0xA, None))
    story = 3 if label == "blocked-story" else 2
    actor = 0xA if label == "blocked-actor" else 0xC
    selection = {"wait": 0, "prepare": 1}.get(label)
    expected.extend(visit(rom, layout, story, actor, selection, FIXTURES.get(label)))
    expected.append(("screen", CASES[label][2][-1]))
    expected.append(("outcome", "3 01" if label == "wait" else f"{story} 00"))
    actual = []
    for _, kind, value in rows:
        if kind == "event":
            value = value.split()[0]
            if value not in ("401", "842", "40D"):
                continue
        elif kind in ("sram", "done"):
            continue
        actual.append((kind, value))
    for index, (observed, wanted) in enumerate(zip(actual, expected)):
        check(observed == wanted, f"{label} step {index} expected {wanted}, saw {observed}")
    check(len(actual) == len(expected), f"{label} expected {len(expected)} steps, saw {len(actual)}")
