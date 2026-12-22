"""Pidona acquisition menu, company renderer and first fundraising action."""
import struct

from .remaster import check

VERSIONS = {"business": "japanese", "business-english": "english", "business-spanish": "spanish"}
SHOTS = {1200: "board", 1260: "buy", 1380: "winery", 1500: "sugar", 1620: "fisheries",
         1680: "confirm", 1920: "bid", 2040: "funds", 2220: "raised"}
# Required dispatches in order since the preceding capture. The renderer also
# receives cached fragments, repeated calls and other companies in the grid.
REQUIRED = {
    "board": "m293 m13 m14 m15 m16 m17 m18 m296 m297",
    "buy": "",
    "winery": "m298 m310 m313 m314 m315 m308 c87 c88 c89 c87",
    "sugar": "m405 c88",
    "fisheries": "m402 c89 m303",
    "confirm": "m309 m311 m312 m304 c89 m296 m301 m316 m376",
    "bid": "m8 m9 m10 m11 m12 c89 m4 m5",
    "funds": "c86 c105 c198 c199",
    "raised": "c86 m69",
}
COMPANIES = {86: "Hans Trading", 87: "Messana Winery", 88: "Messana Sugar", 89: "Pidona Fisheries"}
RAISED = {"japanese": 83076, "english": 92532, "spanish": 93208}


def verify_db(db):
    rows = db.execute("""SELECT slot,offset,decoded,s.id,s.ja,s.en FROM slots n
              JOIN strings s ON s.category=n.category AND s.id=n.slot+1
              WHERE n.category='companies' AND slot BETWEEN 86 AND 89 ORDER BY slot""").fetchall()
    check(len(rows) == 4, "Missing Pidona companies")
    for slot, offset, name, key, ja, en in rows:
        check(offset == 0x3D3E40 + 14*slot and key == slot+1 and name == ja and en == COMPANIES[slot],
              f"Company mapping changed at {slot}")
    expected = {4: [1086], 8: [1090], 13: [960], 14: [961, 996], 15: [962],
                308: [1312], 309: [1020], 310: [1019], 376: [21,22,23,24,25,27,28,29,30]}
    for slot, ids in expected.items():
        rows = db.execute("""SELECT m.id FROM description_matches m JOIN strings s USING(category,id)
                JOIN descriptions d USING(section,slot)
                WHERE m.section='business' AND m.slot=? AND m.category=? AND d.decoded=s.ja
                AND length(trim(s.en))>0 ORDER BY m.id""",
                          (slot, "trade_routes" if slot == 376 else "system"))
        check([row[0] for row in rows] == ids, f"Check business text candidates for slot {slot}")


def render(rom, version, value):
    kind, number, address, size = value.split()
    slot = int(number)
    spanish = version == "spanish"
    if kind == "company":
        # FF also passes through this routine for empty funding slots.
        check(0 <= slot < 203 or slot == 255, f"Unexpected company {slot}")
        start = (struct.unpack_from("<H", rom, 0x2DEC40 + 2*slot)[0] if spanish
                 else 0x3E40 + 14*slot)
        length = 14
    else:
        check(kind == "message" and 0 <= slot < 536, f"Unexpected business message {value}")
        table = 0x3D5D99 if spanish else 0x3D7800
        start, end = struct.unpack_from("<HH", rom, table + 2*slot)
        length = end - start
        if not spanish:
            start += 0x7D00
    check((int(address, 16), int(size)) == (0xFD0000 + start, length),
          f"Wrong business text address or length for {value}")
    return kind[0] + number


def state(name, value, version):
    capital, cursor, company, raw, fee, opponent, player, estimate = value.split()
    check(int(capital) == 100000, f"Capital changed at {name}")
    if name in ("board", "buy"):
        return
    # Fees and bids are packed decimal. Read the trace as decimal digits,
    # rejecting invalid nibbles. The binary field need not equal the listed price.
    selection = {"winery": (0, 87, 2060000, 204000), "sugar": (1, 88, 104000, 10400)}
    expected = selection.get(name, (2, 89, 204000, 20400))
    check((int(company), int(raw), int(fee)) == expected[1:], f"Company or fee changed at {name}")
    if name in ("winery", "sugar", "fisheries", "confirm"):
        check(int(cursor) == expected[0], f"Wrong company cursor at {name}")
        return
    other = 151516 if version == "spanish" and name != "bid" else 141688
    ours = RAISED[version] if name == "raised" else 0
    check((int(opponent), int(player)) == (other, ours), f"Wrong bids at {name}")
    if name == "funds":
        check(int(estimate) == 86000, "Wrong estimate for Hans Trading")


def verify(rows, rom, version):
    shots = dict(SHOTS)
    if version == "spanish":
        # A rival bid intervenes before the funding list opens.
        del shots[2040]
        shots.update({2220: "funds", 2340: "raised"})
    setup = [("sram", "8192"), ("request", "800 00"), ("request", "846 00"),
             ("redirect", "ACB 10"), ("request", "AE2 10"), ("trade", "0A 01")]
    check([(k,v) for _,k,v in rows[:6]] == setup and rows[0][0] == 0, "Wrong business setup")
    check(rows[-1] == (max(shots), "done", "raised"), "Incomplete business replay")
    check(all(a[0] <= b[0] for a,b in zip(rows, rows[1:])), "Reversed business timestamps")
    check([(f,v) for f,k,v in rows if k == "screen"] == list(shots.items()), "Wrong business captures")
    calls = []
    pending = None
    for frame, kind, value in rows[6:-1]:
        if pending is not None:
            check(kind == "state" and shots.get(frame) == pending, f"Missing state at {pending}")
            state(pending, value, version)
            pending = None
        elif kind == "render":
            calls.append(render(rom, version, value))
        else:
            check(kind == "screen", f"Unexpected business trace entry {kind}")
            remaining = iter(calls)
            for token in REQUIRED[value].split():
                check(token in remaining, f"Missing {token} before {value}")
            calls.clear()
            pending = value
    check(pending is None and not calls, "Incomplete final business capture")


def mask(im, name):
    check(im.size == (512, 448), "Unexpected business resolution")
    if name in ("winery", "sugar", "fisheries"):
        im.paste(0, (490, 296, 502, 302))  # blinking scroll arrow
    if name in ("bid", "raised", "funds"):
        # Moving stripes and animated coins surround the fixed text panels.
        boxes = ([(268, 104, 494, 214), (0, 288, 512, 414)] if name == "funds"
                 else [(0, 30, 512, 78), (0, 350, 512, 414)])
        panels = [im.crop(box) for box in boxes]
        im.paste(0, (0, 0, *im.size))
        for box, panel in zip(boxes, panels):
            check(len(set(panel.getdata())) > 1, f"Blank panel at {name}")
            im.paste(panel, box)
