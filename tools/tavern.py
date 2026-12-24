"""Line 59720 in the Sinon tavern. Route tags in the two languages need separate parsing."""
import json

from . import sfc
from .remaster import check

# Roster position, protagonist ID in RAM, stop frame after the next branch.
ROUTES = {"julian": (0, 0, 5940), "thomas": (1, 3, 6240), "khalid": (3, 4, 4530),
          "sarah": (4, 2, 5880), "ellen": (5, 1, 6300), "monika": (6, 6, 10740)}
CASES = {"tavern-"+hero: (route, end, ("request", "answer", "follow"))
         for hero, (route, _, end) in ROUTES.items()}
LINE = 59720
TAIL = 0x3C19BC


def split(cells):
    """Accept only this block's six non-nested alternatives and one shared pause."""
    result = {}
    current = None
    tokens = sfc.symbols(cells)
    check(tokens and tokens[-1] == "*pause", "Expected a shared tavern pause")
    for token in tokens[:-1]:
        if current is None:
            hero = "monika" if token == "*monica" else token[1:]
            check(token.startswith("*") and hero in ROUTES and hero not in result,
                  f"Unexpected tavern route {token}")
            current = token
            result[hero] = []
        elif token == "*end" + current[1:]:
            check(result[hero], f"Empty tavern text for {hero}")
            result[hero].append("*pause")
            current = None
        else:
            check(not token.startswith("*") or token == "*newline" or sfc.NPC.fullmatch(token),
                  f"Unexpected tavern directive {token}")
            result[hero].append(token)
    check(current is None and result.keys() == ROUTES.keys(), "Incomplete tavern routes")
    return result


def variants(ja, en, mapping):
    """Pair by protagonist and encode the two disjoint text spans per route."""
    japanese, english = split(ja), split(en)
    inv = sfc.reverse(mapping)
    for hero in ROUTES:
        player = hero == "thomas"
        prefix = ["*NPCname $03"] if player else list("トム")
        names = (prefix if player else []) + ["*NPCname $01"]
        for lang in (japanese, english):
            check([t for t in lang[hero] if sfc.NPC.fullmatch(t)] == names,
                  f"Wrong name variables for {hero}")
            if not player:
                check(lang[hero] == lang["julian"], f"Review distinct tavern wording for {hero}")
        text = japanese[hero]
        check(text[:len(prefix)] == prefix and text[len(prefix):] == japanese["julian"][2:],
              f"Wrong shared Japanese fragment for {hero}")
        check(english[hero] == (["*NPCname $03"] if player else list("Tom")) + english["julian"][3:],
              f"Review English tavern address for {hero}")
        codes = [sfc.control(t) or inv.get(t) for t in text]
        check(all(codes), f"Unmapped tavern character for {hero}")
        start = 0x3C19B6 if player else 0x3C19BA
        head, tail = b"".join(codes[:len(prefix)]), b"".join(codes[len(prefix):])
        check(len(head) == 2 and len(tail) == 17, "Tavern text span changed")
        yield hero, text, english[hero], start, head, tail


def save(db, mapping, display):
    ja, en = db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=?", (LINE,)).fetchone()
    spans = {}
    for hero, japanese, english, offset, head, tail in variants(json.loads(ja), json.loads(en), mapping):
        db.execute("INSERT INTO route_dialogue VALUES (?,?,?,?,?,?,?,?)",
                   (LINE, hero, 0x84A, offset, TAIL, display(japanese), display(english),
                    0x84B if hero in ("thomas", "sarah") else 0x84C))
        spans[offset] = head
        spans[TAIL] = tail
    return spans.items()


def verify_db(db):
    rows = db.execute("""SELECT hero,event_id,prefix_offset,tail_offset,next_event,ja,en
                         FROM route_dialogue WHERE line=?""", (LINE,)).fetchall()
    check({r[0] for r in rows} == ROUTES.keys(), "Rebuild the six tavern variants")
    for hero, event, prefix, tail, after, ja, en in rows:
        thomas = hero == "thomas"
        check(event == 0x84A and prefix == (0x3C19B6 if thomas else 0x3C19BA) and tail == TAIL
              and after == (0x84B if hero in ("thomas", "sarah") else 0x84C),
              f"Wrong tavern locations for {hero}")
        check(ja.startswith("[*NPCname $03]" if thomas else "トム")
              and en.startswith("[*NPCname $03]" if thomas else "Tom,")
              and all(t.count("[*NPCname $01]") == 1 and t.endswith("⏸") for t in (ja, en)),
              f"Check tavern names for {hero}")
    speakers = db.execute("SELECT command FROM events WHERE line IN (59710,59782) ORDER BY line")
    check(list(speakers) == [("speak ユリアン,down,M,left",), ("speak トーマス",)],
          "Tavern speakers changed")


def expected_trace(label, rom):
    hero = label.removeprefix("tavern-")
    _, actor, _ = ROUTES[hero]
    kitchen = hero in ("sarah", "thomas")
    before = {"khalid": [0x847], "monika": [0x840, 0x841, 0x401, 0x842, 0x843, 0x848, 0x849]}
    chain = [0x800] + before.get(hero, [0x846, 0x848, 0x849])
    # Preserve the order of calls, script fetches, nested name reads and captures.
    want = [("event", f"{event:03X}") for event in chain]
    caller = "847 FC1834" if hero == "khalid" else "849 FC192A"
    want.extend([("caller", f"84A {caller} {actor:02X}"), ("event", "84A")])
    flag = {"sarah": "CA", "thomas": "AC"}.get(hero, "AA")

    def fetch(*pcs):
        for pc in pcs:
            want.append(("read", f"FC{pc:04X} {rom[0x3C0000+pc]:02X}"))
            if pc in (0x19AF, 0x1A6D, 0x1A72):
                want.append(("gate", f"{pc:04X} {flag}"))

    def name(source, data):
        want.append(("source", source))
        want.extend(("read", f"{0x7ED56D+i:06X} {b:02X}") for i,b in enumerate(bytes.fromhex(data)))

    fetch(0x19A7, 0x19AB, 0x19AF)
    if hero == "thomas":
        fetch(0x19B2, 0x19B6)
        name("player", "95E5A08E82838485")
        fetch(0x19B8)
    else:
        fetch(0x19B4, 0x19BA, 0x19BB)
    fetch(0x19BC, 0x19BD, 0x19BE)
    if hero == "ellen":
        name("player", "85ABAE8283848586")
    else:
        name("table", "85ABAE")
    fetch(0x19C0, 0x19C1, 0x19C2, *range(0x19C4, 0x19CD))
    want.append(("screen", "request"))
    fetch(0x19CD, 0x19D3, 0x19D5, 0x19D6, 0x19D8, *range(0x19D9, 0x19E3))
    want.append(("screen", "answer"))
    fetch(0x19E3, 0x19E4, 0x19E5, 0x1A6D)
    if hero != "sarah":
        fetch(0x1A72)
    if kitchen:
        pc = "1A70" if hero == "sarah" else "1A75"
        want.extend([("caller", f"84B 84A FC{pc} {actor:02X}"), ("event", "84B")])
        fetch(0x1B92)
        want.append(("screen", "follow"))
        fetch(0x1B93)
    else:
        fetch(0x1A77, 0x1AA2)
        want.append(("screen", "follow"))
        fetch(0x1AA3, 0x1B60)
        want.extend([("caller", f"84C 84A FC1B61 {actor:02X}"), ("event", "84C")])
    return want


def verify(label, rows, rom, *, controls_only=False):
    want = expected_trace(label, rom)
    if controls_only:
        # The complete 84A dispatch and name stream is checked by sinon.verify_trace.
        want = [(k,v) for k,v in want if k not in ("read","source")]
    actual = [(k, v.split()[0] if k == "event" else v) for _, k, v in rows[1:-1]]
    for i, (seen, expected) in enumerate(zip(actual, want)):
        check(seen == expected, f"{label} trace entry {i} expected {expected}, saw {seen}")
    check(len(actual) == len(want), f"{label} incomplete or extra trace entries")
