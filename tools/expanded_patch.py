"""Private 8 MiB ExHiROM export from the unheadered Japanese Rev 1 source."""
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from . import latest, regression as r, sfc
from .remaster import check

SOURCE_SIZE = 0x400000
SIZE = 2 * SOURCE_SIZE


def validate(image, digest):
    check(len(image) == SIZE and r.sha(image) == digest, 'Wrong expanded ROM')
    header = image[0xffc0:0xffe0]
    check(header == image[0x40ffc0:0x40ffe0] and header[21:25] == bytes.fromhex('35020d03'),
          'Wrong ExHiROM headers')
    total = sum(image) & 65535
    check(header[-4:] == (total ^ 65535).to_bytes(2, 'little') + total.to_bytes(2, 'little'),
          'Wrong expanded checksum')


def encode(source, image, digest):
    check(len(source) == SOURCE_SIZE and r.sha(source) == sfc.SHA256, 'Expected Japanese Rev 1')
    validate(image, digest)
    # Keep all record starts aligned, so no record starts at the reserved IPS EOF offset.
    # Write every new byte, including zeroes, independently of how the patcher fills space.
    spans = []
    block = 256
    for pos in range(0, SIZE, block):
        if image[pos:pos+block] == source[pos:pos+block]:
            continue
        if spans and pos == end and spans[-1]['size'] + block <= 65535:
            spans[-1]['size'] += block
        else:
            spans.append(dict(offset=f'{pos:06X}', size=block))
        end = pos + block
    return latest.ips(image, spans)


def apply(source, patch):
    """Verify the literal IPS stream with actual file growth, rejecting holes and overlaps."""
    check(len(source) == SOURCE_SIZE and r.sha(source) == sfc.SHA256, 'Expected Japanese Rev 1')
    check(patch.startswith(b'PATCH') and patch.endswith(b'EOF'), 'Bad IPS signature')
    cursor, end, limit = 5, 0, len(patch) - 3
    result = bytearray(source)
    while cursor < limit:
        check(cursor + 5 <= limit, 'Short IPS header')
        start = int.from_bytes(patch[cursor:cursor+3], 'big')
        count = int.from_bytes(patch[cursor+3:cursor+5], 'big')
        cursor += 5
        check(end <= start <= len(result) and start != 0x454f46 and count > 0 and
              start + count <= SIZE and cursor + count <= limit, 'Invalid expanded record')
        end = start + count
        result[start:end] = patch[cursor:cursor+count]
        cursor += count
    check(len(result) == SIZE, 'Incomplete expansion')
    return bytes(result)


def export(source, image, digest, name, dest=latest.DEST):
    check(re.fullmatch('[A-Za-z0-9-]+', name), 'Invalid build name')
    patch = encode(source, image, digest)
    rom_name = f'RS3-English-{name}-ExHiROM.sfc'
    ips_name = f'RS3-JP-v1.1-to-English-{name}-ExHiROM.ips'
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as tmp:
        rom, ips = Path(tmp) / rom_name, Path(tmp) / ips_name
        rom.write_bytes(image)
        ips.write_bytes(patch)
        check(apply(source, ips.read_bytes()) == rom.read_bytes() == image, 'Patch does not reproduce ROM')
        for path in (rom, ips):
            target = dest / path.name
            check(not target.is_symlink() and (not target.exists() or target.read_bytes() == path.read_bytes()),
                  'Different existing file ' + target.name)
        for path in (rom, ips):
            target = dest / path.name
            if not target.exists():
                os.link(path, target)
    return dest / rom_name, dest / ips_name
