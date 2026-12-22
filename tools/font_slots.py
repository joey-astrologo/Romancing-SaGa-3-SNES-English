"""Exercise the integrated renderer's entire 128-slot allocation in a temporary copy."""
import argparse
from contextlib import closing
from dataclasses import replace
import json
from pathlib import Path
import sqlite3
import struct
import tempfile

from . import cartridge, combined, regression as r, relocation
from .remaster import check


def fixture(image, pages, used):
    """Give repeated letters new indices without changing their appearance or size."""
    widths, masks = cartridge.FINAL_WIDTHS, cartridge.TRIAL_MASKS
    slots = cartridge.FONT_SLOTS
    check(0 < used < slots and
          image[widths+used:widths+slots+1] == b"\xff"*(slots-used+1) and
          image[masks+64*used:masks+64*slots] == b"\xff"*(64*(slots-used)),
          "Font slots already occupied")
    trial = bytearray(image)
    seen = set()
    dest = used
    mapped = []
    for page in pages:
        tokens = []
        for pos,token in page.dispatches():
            check(image[pos:pos+len(token)] == token, "Unexpected opening token")
            data = bytearray(token)
            if 0x50 <= token[0] <= 0x5f:
                for i, code in enumerate(token[1:],1):
                    src = code-128
                    check(0 <= src < used, "Unexpected glyph index")
                    a = masks+64*src
                    # Use letters with ink so an incorrect mask can change the tiles.
                    if src in seen and dest < slots and any(image[a:a+64]):
                        trial[widths+dest] = image[widths+src]
                        b = masks+64*dest
                        trial[b:b+64] = image[a:a+64]
                        data[i] = 128+dest
                        dest += 1
                    seen.add(src)
            trial[pos:pos+len(data)] = data
            tokens.append(bytes(data))
        mapped.append(replace(page,tokens=tuple(tokens)))
    check(dest == slots, "Insufficient repeated letters")
    checksum = sum(trial) & 0xffff
    struct.pack_into("<HH",trial,relocation.HEADER,checksum^0xffff,checksum)
    return bytes(trial),tuple(mapped)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("reference", type=Path, help="successful regression directory with --combined")
    reference = ap.parse_args().reference
    report = json.loads((reference/"results.json").read_text())
    check(report["passed"] and "combined" in report, "Need a passing combined run")
    rom, layout, room = r.verify_db(r.rom_bytes())
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        study = r.opening_fit.measure(db,rom,layout)
        lines = r.font.english(db)
    image, records, pages, info = combined.build(rom,layout,study,room,lines,**combined.VARIANTS["integrated"])
    trial, mapped = fixture(image,pages,info["glyphs"])
    root = Path(tempfile.mkdtemp(prefix="font-slots-",dir=r.WORK))
    print(root,flush=True)
    observed = bytearray()
    comparisons = 0
    for label,route in (("finale-julian",0),("english-prepare",7)):
        key = "mesen-combined-"+label
        base = reference/key
        case = report["cases"][key]
        check(case["rom"]==report["combined"]["sha256"] and key in report["combined"]["pairs"],
              "Unverified reference cartridge")
        opening = route == 0
        result = r.run_case(root,trial,"mesen","integrated-"+label,r.fills()["FF"],route,
                            layout,room if opening else records,english_lines=None if opening else lines,
                            page=mapped if opening else None,storage="slots" if opening else "trial")
        folder = root/("mesen-integrated-"+label)
        r.compare(result,json.loads((base/"observed.json").read_text()))
        check(len(result) == case["comparisons"], "Missing reference screens")
        comparisons += len(result)
        relocation.compare_rows(r.read_trace(base),r.read_trace(folder))
        combined.verify_masks(folder,opening)
        observed.extend((folder/"masks.bin").read_bytes())
    check(set(observed)==set(range(cartridge.FONT_SLOTS)), "Missing font slots")
    result = dict(integrated=info["sha256"],fixture=r.sha(trial),slots=len(set(observed)),
                  reads=len(observed),comparisons=comparisons)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)


if __name__ == "__main__":
    main()
