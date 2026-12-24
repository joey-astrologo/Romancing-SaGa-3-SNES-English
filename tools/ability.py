"""Link the Tomahawk menu reader to Ellen's first battle in Japanese Rev 1."""
import hashlib

from . import battle
from .remaster import check

LAST = 16760
SHOTS = {10680: "hand_axe", 10700: "tomahawk", 10730: "wolf", 10750: "fairy",
         11485: "call", 11570: "throw", 11650: "damage", 12360: "remaining", 16740: "technique"}
# Actor, action, target and weapon in hex. WP and two HP readings in decimal.
COMBAT = {
    10680: "01 03 FF 1E 10 74 88",
    10700: "01 38 FF 1E 10 74 88",
    10730: "01 38 80 1E 10 74 88",
    10750: "01 38 81 1E 10 74 88",
    11460: "01 38 81 1E 10 54 88",
    11485: "01 38 81 1E 9 54 88",
    11570: "01 38 81 1E 9 54 7",
    11650: "01 38 81 1E 9 54 7",
    12360: "01 38 FF 1E 9 0 11",
}


def verify_db(db):
    rows = db.execute("""SELECT name_offset, name, lookup_offset, help_slot, help_offset,
             remaster_id, archive_ja, archive_en, description, ja, en
             FROM skill_review WHERE skill=56""").fetchall()
    check(len(rows) == 1 and rows[0][:8] == (0x3D29F0, "トマホーク", 0x3E94FB, 39,
                                             0x3D64E8, 57, "トマホーク", "Tomahawk"),
          "Tomahawk references changed")
    # Pin all three reviewed descriptions while leaving their text in the private DB.
    digest = hashlib.sha256("\0".join(rows[0][8:]).encode()).hexdigest()
    check(digest == "46ed99819a577b3a9ab27604d6f74b9c29a2f9f742c52666612c076a0d83b6a1",
          "Tomahawk descriptions changed")


def axe_pattern(image):
    """Compare the three sprite colors near the fairy, allowing quarter turns."""
    colors = ((173, 99, 33), (247, 247, 214), (49, 49, 49))
    # The last handle pixels reach scanline 182 on the descending rotation.
    points = [(x, y) for x in range(88, 144) for y in range(125, 183)
              if image.getpixel((x, y)) == colors[0]]
    check(len(points) == 27, "Missing or changed Tomahawk handle")
    left = min(x for x, _ in points) - 1
    top = min(y for _, y in points) - 1
    pixels = {}
    for x in range(15):
        for y in range(15):
            color = image.getpixel((left+x, top+y))
            if color in colors:
                pixels[x, y] = colors.index(color)
    check(len(pixels) == 133, "Incomplete Tomahawk sprite")
    turns = []
    for _ in range(4):
        turns.append(bytes(pixels.get((x, y), 3) for x in range(15) for y in range(15)))
        pixels = {(14-y, x): v for (x, y), v in pixels.items()}
    return min(turns)


def verify_combat(rows):
    samples = [(f, v) for f, k, v in rows if k == "combat"]
    check(samples == list(COMBAT.items()), "Tomahawk command, target, WP or HP changed")


def verify_reads(rows, rom):
    check([(f, v) for f, k, v in rows if k == "skill"] == [(16651, "38")],
          "Incorrect skill ID in menu")
    loads = []
    for frame, kind, value in rows:
        if kind != "load":
            continue
        address, byte = (int(part, 16) for part in value.split())
        offset = address - 0xC00000
        check(0 <= offset < len(rom) and rom[offset] == byte, f"Invalid ROM read at {address:06X}")
        loads.append((frame, offset))
    # Adjacent bytes are often read twice, including one byte of lookahead.
    names = [a for f, a in loads if f == 16533]
    help_reads = [a for f, a in loads if f == 16651]
    check(len(names) + len(help_reads) == len(loads), "Unexpected skill read timing")
    check(list(dict.fromkeys(names)) == list(range(0x3D29F0, 0x3D29FB)), "Wrong skill name reads")
    check(help_reads[:7] == [0x3E94FB, 0x3D604E, 0x3D604F, 0x3D6050, 0x3D6051, 0x3D604E, 0x3D604F],
          "Wrong skill lookup or help pointers")
    body = help_reads[7:]
    check(set(body) == set(range(0x3D64E8, 0x3D64FF)), "Incomplete skill description reads")
    # The layout pass finds the full-width space before the two rendered lines.
    check(body[:12] == [0x3D64E8, *range(0x3D64EA, 0x3D64F5)], "Unexpected first line break")


def verify(rows, events, rom):
    check(events == list(battle.EVENTS + battle.EVENTS[8:]), "Wrong battle sequence")
    check([(f, v) for f, k, v in rows if k == "screen"] == list(SHOTS.items()),
          "Wrong ability capture timing")
    verify_combat(rows)
    verify_reads(rows, rom)
