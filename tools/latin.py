"""Original proportional bitmap lettering for the room and opening pilots."""
from .remaster import check

# Each pair of hex digits is one ink row, most significant used bit at left.
# Ascenders start on scanline 2. Lowercase starts on 5, baseline on 11.
GLYPHS = {
    "C": (2, "1e21204040404020211e"),
    "N": (2, "41416151494945434141"),
    "W": (2, "818181818199a5a54242"),
    "a": (5, "0e11010f11110f"),
    "c": (5, "0e11101010110e"),
    "d": (2, "0101010f11111111110f"),
    "e": (5, "0e11111f10110e"),
    "f": (2, "0304040f040404040404"),
    "h": (2, "10101016191111111111"),
    "i": (2, "01000001010101010101"),
    "m": (5, "6e494949494949"),
    "n": (5, "16191111111111"),
    "o": (5, "0e11111111110e"),
    "p": (5, "1e11111111111e1010"),
    "r": (5, "0b0c0808080808"),
    "s": (5, "0f10100e01011e"),
    "t": (3, "04040f040404040403"),
    "u": (5, "1111111111110f"),
    "w": (5, "41414149492a22"),
    "?": (2, "0e111101020404000004"),
    ",": (10, "010102"),
    ".": (10, "0101"),
    " ": (0, "00"),
}


# The order of GLYPHS is part of the compiled room cartridge. Extend only
# the opening layout study so the existing room masks and indices stay fixed.
OPENING = {
    **GLYPHS,
    "!": (2, "01010101010101000001"),
    "'": (2, "010101"),
    "-": (8, "0f"),
    "H": (2, "414141417f4141414141"),
    "I": (2, "07020202020202020207"),
    "L": (2, "2020202020202020203f"),
    "S": (2, "1e2120201c020101211e"),
    "T": (2, "7f080808080808080808"),
    "b": (2, "1010101e11111111111e"),
    "g": (5, "0f111111110f01010e"),
    "k": (2, "10101011121418141211"),
    "l": (2, "01010101010101010101"),
    "y": (5, "11111111110f01010e"),
}


def letter(char, glyphs=GLYPHS):
    check(char in glyphs, f"Unsupported pilot character {char!r}")
    y, encoded = glyphs[char]
    rows = bytes.fromhex(encoded)
    width = max(rows).bit_length()
    ink = {(x, y+i) for i,row in enumerate(rows) for x in range(width)
           if row & (1 << (width-1-x))}
    return ink, width+1 if width else 4


def compose(text, glyphs=GLYPHS):
    """Return foreground pixels and occupied width including a one-pixel outline."""
    pen = 1
    pixels = set()
    for char in text:
        ink, advance = letter(char, glyphs)
        pixels.update((pen+x, y) for x,y in ink)
        pen += advance
    check(pixels, "Empty line")
    return pixels, max(x for x,y in pixels)+2
