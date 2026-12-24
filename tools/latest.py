"""Export the local four-event pilot and its headerless Japanese Rev 1 patch."""
from contextlib import closing
import hashlib
import os
from pathlib import Path
import sqlite3
import tempfile

from . import arrival, combined, exchange, font, kitchen, lettering, opening_fit, ride, sfc, ship, tavern_end
from .build import ROOT, WORK
from .remaster import check

DEST = ROOT/"build"/"latest-build"
ROM = "RS3-English-Pilot.sfc"
PATCH = "RS3-JP-v1.1-to-English-Pilot.ips"


def ips(image, spans):
    """One literal IPS record per audited edit, including the checksum."""
    patch = bytearray(b"PATCH")
    end = 0
    for span in spans:
        offset, size = int(span["offset"],16), span["size"]
        check(end <= offset < 1 << 24 and offset != 0x454F46 and
              0 < size <= 65535 and offset+size <= len(image), "Invalid IPS span")
        end = offset + size
        patch.extend(offset.to_bytes(3,"big") + size.to_bytes(2,"big"))
        patch.extend(image[offset:end])
    return bytes(patch) + b"EOF"


def apply(source, patch):
    """Read back the literal, same-size subset emitted by this exporter."""
    check(patch.startswith(b"PATCH") and patch.endswith(b"EOF"), "Invalid IPS signature")
    result = bytearray(source)
    cursor, end = 5, 0
    while cursor < len(patch)-3:
        offset = int.from_bytes(patch[cursor:cursor+3],"big")
        size = int.from_bytes(patch[cursor+3:cursor+5],"big")
        cursor += 5
        check(offset != 0x454F46 and end <= offset and size > 0 and cursor+size <= len(patch)-3
              and offset+size <= len(result), "Invalid IPS record")
        end = offset + size
        result[offset:end] = patch[cursor:cursor+size]
        cursor += size
    return bytes(result)


def export(source, image, report, dest=DEST, *, rom_name=ROM, patch_name=PATCH):
    check(hashlib.sha256(source).hexdigest() == sfc.SHA256, "Expected Japanese Rev 1")
    check(hashlib.sha256(image).hexdigest() == report["sha256"], "Wrong combined image")
    check(rom_name==Path(rom_name).name and rom_name.endswith(".sfc") and
          patch_name==Path(patch_name).name and patch_name.endswith(".ips"), "Expected ROM and IPS filenames")
    patch = ips(image, report["spans"])
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    # Only refresh generated files. Keep saves, states and user notes intact.
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        rom_path, ips_path = Path(tmp)/rom_name, Path(tmp)/patch_name
        rom_path.write_bytes(image)
        ips_path.write_bytes(patch)
        check(apply(source, ips_path.read_bytes()) == rom_path.read_bytes() == image,
              "IPS did not reproduce the combined ROM")
        for path in (ips_path, rom_path):
            os.replace(path, dest/path.name)


def pilot():
    """Rebuild the current pilot in memory without exporting it."""
    from . import regression
    rom, layout, room_layout = regression.verify_db(regression.rom_bytes())
    with closing(sqlite3.connect((WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        study = opening_fit.measure(db,rom,layout)
        lines = font.english(db)
        ride_lines = ride.english(db)
        arrival_lines = arrival.english(db)
        exchange_lines = exchange.english(db)
        kitchen_lines = kitchen.english(db)
        ship_lines = ship.english(db)
        ending_lines = tavern_end.english(db)
    trial = combined.build(rom, layout, study, room_layout, lines, face=lettering.BOLD,
                           ride_lines=ride_lines, arrival_lines=arrival_lines,
                           exchange_lines=exchange_lines, kitchen_lines=kitchen_lines,
                           ship_lines=ship_lines, ending_lines=ending_lines,
                           **combined.VARIANTS["integrated"])
    return rom, trial


def build_latest():
    rom, (image, _, _, report) = pilot()
    export(rom, image, report)
    print(DEST/ROM, report["sha256"])
    print(DEST/PATCH, "verified against the combined ROM")
