"""Check the Japanese Rev 1 battle feedback against ROM, video RAM and screen pixels."""
import hashlib

from .remaster import check

# Glyph indices relative to the first digit. Tile 11 is shared by both effects.
WORDS = {"miss": (10, 11), "stun": (11, 12, 13)}
# One verified ordinary battle. x and y mark the top left of the settled label.
POSITIONS = {"miss": (228, 160), "stun": (160, 144)}
GRAY = (None, 255, 239, 222, 206, 189, 173, 0)
FRAMES = (*range(11032, 11105, 8), *range(12720, 12785, 8))
EVENTS = (0x800, 0x846, 0x848, 0x849, 0x84A, 0x84C, 0xB4B, 0xB49,
          0x804, 0xB45, 0xB41, 0xB47, 0xB42, 0xB43, 0xB44)


def locations(index):
    check(0 <= index <= 14, "Unknown battle glyph")
    start = 0x22F89A + index * 26 + (32 if index >= 8 else 0)
    vram = 0x8820 + index * 64 + (0x200 if index >= 8 else 0)
    return start, vram


def expand(record):
    """Expand one literal three-plane record to a SNES sprite tile."""
    check(len(record) == 26 and record[:2] == b"\x00\x18", "Expected literal tile record")
    tile = bytearray(32)
    tile[0:16:2], tile[1:16:2], tile[16::2] = record[2:10], record[10:18], record[18:]
    return bytes(tile)


def pixels(tile):
    check(len(tile) == 32 and not any(tile[17::2]), "Unexpected fourth plane")
    for y in range(8):
        for x in range(8):
            yield sum(((tile[2*y+offset] >> (7-x)) & 1) << i
                      for i, offset in enumerate((0, 1, 16)))


def verify_sprites(rom, video):
    check(len(video) == 4096, "Incomplete battle VRAM snapshot")
    check(video[:2048] == rom[0x26F200:0x26FA00], "Battle status sprites changed")
    tiles = {}
    for i in range(15):
        addr, dest = locations(i)
        tile = expand(rom[addr:addr+26])
        check(video[dest-0x8000:dest-0x8000+32] == tile, f"Glyph {i} differs at VRAM {dest:04X}")
        tiles[i] = tile
    return tiles


def stencil(tiles, name):
    x0, y0 = POSITIONS[name]
    result = {}
    for col, index in enumerate(WORDS[name]):
        for i, value in enumerate(pixels(tiles[index])):
            if value:
                result[x0+8*col+i%8, y0+i//8] = (GRAY[value],)*3
    check(len(result) >= 40, f"Empty battle label {name}")
    return result


def visual_key(pattern):
    return hashlib.sha256(b"".join(bytes([x,y,*rgb]) for (x,y),rgb in sorted(pattern.items()))).hexdigest()


def inspect(folder, rom):
    from PIL import Image
    for frame in (11072, 12752):
        tiles = verify_sprites(rom, (folder/f"sprites_{frame}.bin").read_bytes())
    patterns = {name: stencil(tiles, name) for name in WORDS}
    found = {name: [] for name in WORDS}
    for frame in FRAMES:
        path = folder / f"battle_{frame}.png"
        with Image.open(path) as im:
            check(im.format == "PNG" and im.size == (256,224), f"Bad battle capture {frame}")
            image = im.convert("RGB")
            for name, pattern in patterns.items():
                if all(image.getpixel(xy) == rgb for xy,rgb in pattern.items()):
                    found[name].append(frame)
    for name, frames in found.items():
        check(any(b-a == 8 for a,b in zip(frames, frames[1:])), f"No sustained {name} label")
        (folder/f"{name}.png").write_bytes((folder/f"battle_{frames[0]}.png").read_bytes())
    check(max(found["stun"]) < min(found["miss"]), "Unexpected effect order")
    (folder/"effects.txt").write_text("".join(f"{k} {v}\n" for k,v in found.items()))
    return {name: visual_key(pattern) for name, pattern in patterns.items()}
