"""Japanese Rev 1 dialogue milestones, with separate live and isolated cases."""
import hashlib

from .remaster import check
from . import room, sfc, tavern

# Route, final frame and ordered screenshot names. See tests/mesen/opening.lua.
CASES = {
    **tavern.CASES,
    **room.CASES,
    "door": (7, 8150, ("locked",)),
    "town": (7, 8150, ("reply",)),
    "victory": (7, 8150, ("reply", "continued")),
    "defeat": (7, 8150, ("reply",)),
    "fixed": (0, 1750, ("spoken",)),
    "renamed": (4, 2240, ("entry", "spoken")),
}
KATARINA = [0x800, 0x840, 0x841, 0x401, 0x842, 0xB48, 0xB3A]
# State nibble, terminal event, remaster line.
NPC = {"town": (0, 0x716, 63203), "victory": (1, 0x71B, 63261), "defeat": (2, 0x71C, 63271)}
SPANS = {
    59783: (0x84A, 0x3C19D9, 10),
    62400: (0x401, 0x3B08CF, 15),
    62406: (0x401, 0x3B08E0, 10),
    62408: (0x401, 0x3B08EB, 8),
    63203: (0x716, 0x3BEC73, 45),
    63261: (0x71B, 0x3BED45, 35),
    63271: (0x71C, 0x3BED68, 44),
}
EXTRA = {"player", "source", "expanded", "gate", "choice", "outcome", "fixture"}


def reads(rom, line):
    """Addresses consumed by the interpreter, skipping trailing bytes of kanji."""
    _, start, size = SPANS[line]
    pos = start
    for token in sfc.tokenize(rom[start:start+size]):
        yield pos + 0xC00000
        pos += len(token)


def verify(label, rows, events, rom, room_layout=None):
    if label in tavern.CASES:
        return tavern.verify(label, rows, rom)
    fetches = [int(v, 16) for _, k, v in rows if k == "fetch"]
    extra = [(k, v) for _, k, v in rows if k in EXTRA]
    if label in ("fixed", "renamed"):
        check(events == [0x800, 0x846, 0x848], "Wrong name scene")
        check(rom[0x3C1509:0x3C150B] == b"\x4a\x02", "Expected name command for Sarah")
        if label == "fixed":
            name = rom[0x3D1490:0x3D1498].rstrip(b"P")
            player, source = "00 A6A982AE50505050", "table"
        else:
            name = bytes.fromhex("8CA88283848586AD")
            player, source = "02 " + name.hex().upper(), "player"
        expected = [("player", player), ("source", source), ("expanded", name.hex().upper())]
        wanted = [0xFC1509, *range(0x7ED56D, 0x7ED56D+len(name)), 0xFC150B]
    elif label == "door":
        check(events == KATARINA + [0x402], "Wrong door event")
        check(extra == [("fixture", "406 402")] and not fetches, "Wrong door setup")
        # The second byte of 4F 24 is an operand.
        expected = [0xFB08FA, 0xFB08FB, *range(0xFB08FD, 0xFB090A)]
        check([int(v,16) for _,k,v in rows if k == "adjacent"] == expected,
              "Door script reads changed")
        return
    elif label in room.CASES:
        check(events == KATARINA + [0x400, 0x401] + ([0x40D] if label == "wait" else []),
              "Wrong room entry or choice destination")
        # Event 400 includes a short name expansion through temporary RAM.
        reads_400 = [v for _,k,v in rows if k == "adjacent"]
        digest = hashlib.sha256(" ".join(reads_400).encode()).hexdigest()
        check(len(reads_400) == 126 and digest ==
              "77bfa4bef9eafaa2e22669ec133f8e7df09e96ca5bd43e2ece3a1757c9e543c1",
              "Event 400 reads changed")
        return room.verify(label, [row for row in rows if row[1] != "adjacent"], rom, room_layout)
    else:
        state, target, line = NPC[label]
        check(events == KATARINA + [0x716] + ([target] if state else []), "Wrong townsman branch")
        expected = [("fixture", f"406 716 00 {state:02X}")]
        wanted = [0xFBEC69]
        if state != 1:
            wanted.append(0xFBEC6E)
        else:
            wanted.append(0xFBED44)  # medium window
        text = list(reads(rom, line))
        # Opening the window fetches its first glyph again.
        wanted += [text[0], *text]
    check(extra == expected, f"{label} expected {expected}, observed {extra}")
    check(fetches == wanted, f"{label} script reads changed, inspect trace.tsv")
