"""Monika's timed line between the clouds and the Sinon tavern, event 849."""
from dataclasses import dataclass
import hashlib
import json

from . import cartridge, latin, lettering, relocation, sfc
from .remaster import check

EVENT = 0x849
START, END = 0x3C1867, 0x3C192C
SPEECH, WAIT = 0x3C186F, 0x3C1887
DIGEST = "b10ca55d1c51f2945cc70b6328dd11f45faae9ef0de39810ef7a8a4bd2c44286"
TARGET = 0x3A5E80
LINE = 59594
BLOCKS = (5, 9, 8)


def english(db):
    matches = db.execute("""SELECT event_id,start,end,offset,size FROM event_matches
                            WHERE line=?""", (LINE,)).fetchall()
    check(matches == [(EVENT,START,END,SPEECH,WAIT-SPEECH)], "Unexpected horse speech location")
    cells = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=?", (LINE,)).fetchone()[0])
    check(len(cells)==6 and cells[1::2]==["*newline","*newline","*pause"]
          and all(t and not t.startswith("*") for t in cells[::2]), "Changed horse speech controls")
    return tuple(cells[::2])


@dataclass(frozen=True)
class Ride:
    lines: tuple
    tokens: tuple
    data: bytes

    def dispatches(self):
        pos = TARGET + SPEECH - START
        for token in self.tokens:
            yield pos, token
            pos += len(token)

    def ink(self, line):
        return latin.compose(line, lettering.EXTENDED)[0]


def compile_event(rom, lines, glyphs):
    check(hashlib.sha256(rom[START:END]).hexdigest() == DIGEST, "Unexpected event 849")
    check(len(lines) == 3 and set("".join(lines)) <= glyphs.keys(), "Incomplete horse alphabet")
    widths = tuple(latin.compose(line,glyphs)[1] for line in lines)
    check(tuple((w+15)//16 for w in widths) == (4,9,8), "Changed horse line widths")
    # Row two fills the window so the game advances automatically. One
    # transparent draw on row one makes the extra print time two frames.
    tokens = []
    for row, (line,width) in enumerate(zip(lines,widths)):
        tokens.extend(cartridge.encode_blocks(line,(width+15)//16,glyphs))
        if row == 0:
            tokens.extend((b"\x50", b"\x24"))
    # The SFC uses a timed wait rather than the remaster's input pause.
    # Each wait unit takes two frames. Keep the native window close frame.
    count = len(list(sfc.tokenize(rom[SPEECH:WAIT])))
    check(len(tokens)-count == 2 and rom[WAIT:WAIT+3] == b"\x2b\x40\x2a", "Changed horse timing")
    data = rom[START:SPEECH] + b"".join(tokens) + b"\x2b\x3f" + rom[WAIT+2:END]
    end = TARGET+len(data)
    pool = relocation.banks(rom)["3A"]
    check(pool["end"] <= TARGET and end <= pool["end"]+pool["ff_bytes"]
          and rom[TARGET:end] == b"\xff"*len(data), "Unsafe event 849 placement")
    return Ride(lines,tuple(tokens),data)


def original_trace(rows, monika=False):
    """Restore addresses only after checking the translated bounds and caller."""
    result = []
    for frame,kind,value in rows:
        if kind == "event" and value.startswith("849 "):
            check(value == "849 FA 5E80 5F92", "Wrong horse bounds")
            value = "849 FC 1867 192C"
        if kind == "caller" and value.startswith("84A 849 "):
            check(value.split()[2] == "FA5F90", "Wrong horse transfer operand")
            value = value.replace("FA5F90","FC192A")
        if monika and kind == "event" and value.startswith("401 "):
            check(value == "401 FA 5840 58D7", "Wrong room bounds on Monika's route")
            value = "401 FB 08B4 08FA"
        result.append((frame,kind,value))
    return result
