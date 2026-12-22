"""Audited single-event relocation and the cross-bank room trial."""
import hashlib
import struct

from . import room, sfc
from .remaster import check

HOOK = 0x001B86
ORIGINAL = bytes.fromhex("85 7B E2 20")
HEADER = 0xFFDC
CODE = 0x3A5800
START = 0x3A5840
END = START + room.END - room.START
BUS = 0xC00000
DOOR = "door"
CASES = (*room.CASES, DOOR)


def banks(rom):
    """Only measure the consecutive FF run immediately after each script pool."""
    rows = list(sfc.event_ranges(rom))
    result = {}
    for index, base in enumerate(sfc.BANKS):
        group = rows[1024*index:1024*(index+1)]
        limit = base + 0x10000
        end = stop = group[-1][3]
        while stop < limit and rom[stop] == 0xFF:
            stop += 1
        result[f"{base >> 16:02X}"] = {
            "end": end, "ff_bytes": stop-end, "empty": sum(a == b for _,_,a,b in group),
            "event_bytes": end - base - 0x800,
        }
    return result


def selector(event, start, end, second=None):
    # JSL replaces STA $7B / SEP #$20 after the stock lookup. On entry A is
    # 16-bit. Keep the calculated end, CPU flags and A for the original caller.
    def match(number, first, limit, skip=0):
        check(first < limit and first >> 16 == limit >> 16, "Invalid selector range")
        override = (b"\xA9" + struct.pack("<H", first & 0xFFFF) + b"\x85\x78"
                    + b"\xA9" + struct.pack("<H", limit & 0xFFFF) + b"\x85\x7B"
                    + bytes([0xE2, 0x20, 0xA9, (BUS+first) >> 16, 0x85, 0x7A, 0xC2, 0x20]))
        if skip:
            override += bytes([0x80, skip])  # BRA to restore A and flags
        return b"\xC9" + struct.pack("<H", number) + bytes([0xD0, len(override)]) + override

    extra = b""
    if second:
        check(second[0] != event, "Duplicate selector event")
        extra = match(*second)
    return (bytes.fromhex("85 7B 08 48 A5 8D") + match(event, start, end, len(extra))
            + extra + bytes.fromhex("68 28 E2 20 6B"))


def edits(rom, script=None):
    return event_edits(rom, room, CODE, START, script)


def event_edits(rom, source, code, start, script=None):
    check(hashlib.sha256(rom).hexdigest() == sfc.SHA256, "Expected pristine Japanese Rev 1")
    check(rom[HOOK:HOOK+4] == ORIGINAL, "Selector instructions changed")
    data = rom[source.START:source.END]
    check(hashlib.sha256(data).hexdigest() == source.DIGEST, "Wrong source event")
    if script is None:
        script = data
    end = start + len(script)
    pool = banks(rom).get(f"{code >> 16:02X}")
    check(pool and pool["end"] <= code and end <= pool["end"] + pool["ff_bytes"],
          "Relocation outside measured FF run")
    check(code < start < end and code >> 16 == end >> 16, "Invalid or cross-bank placement")
    stub = selector(source.EVENT, start, end)
    check(code + len(stub) <= start, "Overlapping selector and script")
    return [(HOOK, b"\x22" + (BUS+code).to_bytes(3, "little")), (code, stub), (start, script)]


def audit(rom, image):
    return audit_spans(rom, image, edits(rom), END)


def audit_spans(rom, image, planned, end, *, event=room.EVENT, start=START):
    """Check all bytes, including untouched gaps, and every stock event range."""
    check(len(image) == len(rom), "Relocation changed image length")
    spans = list(planned)
    spans.append((HEADER, image[HEADER:HEADER+4]))
    spans.sort()
    cursor = 0
    changes = []
    for pos, data in spans:
        check(cursor <= pos and image[cursor:pos] == rom[cursor:pos], "Unexpected ROM change")
        cursor = pos+len(data)
        check(image[pos:cursor] == data, f"Wrong patch at {pos:06X}")
        changes.append({"offset": f"{pos:06X}", "size": len(data),
                        "changed": sum(a != b for a,b in zip(rom[pos:cursor],data))})
    check(image[cursor:] == rom[cursor:], "Unexpected ROM change")
    inverse, checksum = struct.unpack_from("<HH", image, HEADER)
    check(inverse ^ checksum == 0xFFFF and sum(image) & 0xFFFF == checksum, "Invalid SNES checksum")
    original = list(sfc.event_ranges(rom))
    check(list(sfc.event_ranges(image)) == original, "Stock event boundaries changed")
    check(all(rom[a:b] == image[a:b] for _,_,a,b in original), "Stock event bytes changed")
    return {"event": f"{event:03X}", "start": f"{BUS+start:06X}", "end": f"{BUS+end:06X}",
            "banks": banks(rom), "stock_ranges": len(original), "spans": changes,
            "changed_bytes": sum(c["changed"] for c in changes), "checksum": f"{checksum:04X}",
            "sha256": hashlib.sha256(image).hexdigest()}


def build(rom):
    """Use an already reassembled Japanese image. No ROM is written here."""
    return apply(rom, edits(rom), END)


def apply(rom, planned, end, *, event=room.EVENT, start=START):
    image = bytearray(rom)
    for pos, data in planned:
        image[pos:pos+len(data)] = data
    # A valid checksum/complement pair always contributes 510 to the byte sum.
    checksum = sum(image) & 0xFFFF
    struct.pack_into("<HH", image, HEADER, checksum ^ 0xFFFF, checksum)
    image = bytes(image)
    return image, audit_spans(rom, image, planned, end, event=event, start=start)


def checked_events(rows):
    """Each dispatch must have its own selector entry in the same frame."""
    selected = None
    for frame, kind, value in rows:
        if kind == "selector":
            check(selected is None, "Duplicate selector entry")
            selected = (frame, value)
            continue
        if kind == "event":
            number = value.split()[0]
            check(selected == (frame, number), "Selector and event disagree")
            selected = None
        yield frame, kind, value
    check(selected is None, "Unfinished selector")


def original_trace(rows):
    """Map verified trial addresses back to the stock layout for exact replay comparison."""
    result = []
    delta = START-room.START
    for frame, kind, value in checked_events(rows):
        if kind == "event":
            if value.split()[0] == "401":
                check(value == f"401 {(BUS+START)>>16:02X} {START&65535:04X} {END&65535:04X}",
                      "Wrong relocated event bounds")
                value = "401 FB 08B4 08FA"
        elif kind in ("fetch", "inline", "transfer", "gate", "menu", "choice"):
            # Only the room logs these fields in the five paired scenarios.
            full = kind in ("fetch", "inline", "transfer")
            field, sep, tail = value.partition(" ")
            address = int(field, 16)
            if not full:
                address += (BUS+START) & 0xFF0000
            check(BUS+START <= address < BUS+END, "Read outside relocated room")
            address -= delta
            value = (f"{address:06X}" if full else f"{address&65535:04X}") + sep + tail
        result.append((frame, kind, value))
    return result


def compare_traces(reference, trial):
    compare_rows(reference, original_trace(trial))


def compare_rows(reference, mapped):
    check(len(mapped) == len(reference), "Relocation changed trace length")
    for index, (before, after) in enumerate(zip(reference, mapped)):
        check(before == after, f"Relocation changed trace row {index} from {before} to {after}")
