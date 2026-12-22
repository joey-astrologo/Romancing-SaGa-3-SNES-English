"""Move the intact Japanese opening to bank FC and compare live dispatches."""
from . import opening, relocation, tavern
from .relocation import BUS
from .remaster import check

CODE = 0x3CE030
START = 0x3CE060
END = START + opening.END - opening.START
# Ordinary cold boots vary by a frame. Give these two routes a paired,
# deterministic baseline. The existing dialogue routes already have one.
BASE = {"julian": 0, "mikhail": 2}
CASES = {**BASE, "fixed": 0, "renamed": 4,
         **{name: route for name, (route, _, _) in tavern.CASES.items()
            if route in opening.PARTY or route == 3}}
NEIGHBORS = {2: (0x845, 0xFC12E6, 0xFC1396), 3: (0x847, 0xFC1564, 0xFC1833)}


def reference(name):
    return "base-" + name if name in BASE else name


def build(rom):
    edits = relocation.event_edits(rom, opening, CODE, START)
    return relocation.apply(rom, edits, END, event=opening.EVENT, start=START)


def original_trace(rows):
    """Map only relocated script pointers. Preserve WRAM, operands and timings."""
    result = []
    active = False
    for frame, kind, value in relocation.checked_events(rows):
        if kind == "event":
            active = value.split()[0] == "846"
            if active:
                check(value == f"846 FC {START&65535:04X} {END&65535:04X}",
                      "Wrong relocated opening bounds")
                value = "846 FC 1399 1564"
        elif kind in ("step", "fetch"):
            check(active, "Opening read outside 846")
            field, sep, rest = value.partition(" ")
            short = kind == "fetch" and len(field) == 4
            address = int(field, 16)
            if short:
                address += 0x7E0000 if 0xD56D <= address < 0xD575 else 0xFC0000
            if not 0x7ED56D <= address < 0x7ED575:
                check(BUS+START <= address < BUS+END, "Read outside relocated opening")
                address -= START-opening.START
                value = (f"{address&65535:04X}" if short else f"{address:06X}") + sep + rest
        result.append((frame, kind, value))
    return result


def check_neighbor(rows, route):
    event, start, last = NEIGHBORS[route]
    current = None
    reads = []
    for _, kind, value in rows:
        if kind == "event":
            current = int(value.split()[0], 16)
        elif kind == "adjacent":
            check(current == event, "Unexpected neighbor dispatch")
            reads.append(int(value, 16))
    check(reads and reads[0] == start and reads[-1] == last and
          all(start <= pc <= last or 0x7ED56D <= pc < 0x7ED575 for pc in reads),
          f"Incomplete neighbor {event:03X}")
    return len(reads)


def verify_pairs(root, read_trace, layout):
    """Compare every frame and argument, and count coverage in the moved copy."""
    from PIL import Image, ImageChops
    seen = set()
    neighbors = {}
    pairs = {}
    for name, route in CASES.items():
        base = root / ("mesen-" + reference(name))
        trial = root / ("mesen-shift-" + name)
        rows = read_trace(trial)
        mapped = original_trace(rows)
        relocation.compare_rows(read_trace(base), mapped)
        if route in NEIGHBORS:
            neighbors[f"{NEIGHBORS[route][0]:03X}"] = check_neighbor(mapped, route)
        seen.update(int(v[:6], 16) for _, kind, v in rows if kind == "step")
        # Both sessions already passed the reviewed visual references. Keep a
        # separate inventory of any full-frame differences outside those checks.
        different = []
        screens = [v for _, k, v in mapped if k == "screen"]
        for shot in screens:
            with Image.open(base/(shot+".png")) as a, Image.open(trial/(shot+".png")) as b:
                check(a.size == b.size, "Opening image dimensions changed")
                box = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).getbbox()
                if box:
                    different.append(shot)
        pairs[name] = {"trace_rows": len(mapped), "screens": len(screens),
                       "different_full_frames": different}
    reached = sum(BUS + START + pos - opening.START in seen for pos, _, _ in layout)
    check(reached == len(layout) == 110, "Incomplete relocated opening coverage")
    return {"records_reached": reached, "neighbor_dispatches": neighbors,
            "paired_traces": list(pairs), "pairs": pairs}
