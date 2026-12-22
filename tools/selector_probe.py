"""Exhaustive CPU tests in disposable Mesen images. No event bodies are run."""
import os
from pathlib import Path
import subprocess
import tempfile

from . import cartridge, relocation, selector, sfc
from .remaster import check


def fixture(image):
    # Enter native mode with DBR = 7E, X = A55A and ID zero. After each lookup,
    # replace the game's RTS with REP #$20 / INC $8D / JMP $1B4C.
    copy = bytearray(image)
    init = bytes.fromhex("78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A2 5A A5 64 8D 4C 4C 1B")
    copy[0xff00:0xff04] = bytes.fromhex("5C 00 1C C0")
    copy[0x1c00:0x1c00+len(init)] = init
    copy[0x1b8e:0x1b95] = bytes.fromhex("C2 20 E6 8D 4C 4C 1B")
    return bytes(copy)


def verify(rom, rows, text):
    lines = text.splitlines()
    check(len(lines) == selector.COUNT, "Incomplete CPU lookup sweep")
    targets = {number:(a,b) for number,a,b in rows}
    counts = []
    for line,(number,_,start,end) in zip(lines,sfc.event_ranges(rom)):
        a,b = targets.get(number,(start,end))
        fields = line.split()
        check(fields[:4] == [f"{number:03X}", f"{(relocation.BUS+a)>>16:02X}",
                             f"{a&65535:04X}", f"{b&65535:04X}"] and len(fields)==5,
              f"Bad CPU destination at {number:03X}")
        count = int(fields[4])
        check(1 <= count <= len(rows).bit_length(), f"Unexpected probe count at {number:03X}")
        counts.append(count)
    return dict(lookups=len(counts), hits=len(rows), unchanged=len(counts)-len(rows),
                max_probes=max(counts), total_probes=sum(counts))


def sweep(folder, emulator, rom, image, rows, table):
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"lookup.sfc"
        data = fixture(image)
        target.write_bytes(data)
        env = dict(os.environ, HOME=tmp, RS_OUT=str(folder), RS_COUNT=str(len(rows)),
                   RS_TABLE=str(relocation.BUS+table))
        lua = Path(__file__).resolve().parents[1]/"tests"/"mesen"/"selector.lua"
        with (folder/"run.log").open("w") as log:
            result = subprocess.run([emulator,"--testrunner","--timeout=30",target,lua],cwd=tmp,
                                    env=env,stdout=log,stderr=subprocess.STDOUT,timeout=45)
        check(result.returncode == 0 and target.read_bytes()==data, f"Lookup sweep failed in {folder}")
    return verify(rom, rows, (folder/"lookups.tsv").read_text())


def stress_image(rom, image, rows, table):
    data = selector.encode(rows)
    end = table + len(data)
    check(end <= cartridge.TRIAL_MASKS or table >= cartridge.TRIAL_MASKS + 64*cartridge.FONT_SLOTS,
          "Stress table overlaps reserved font storage")
    check(rom[table:end] == image[table:end] == b"\xff"*len(data), "Stress table overlaps data")
    trial = bytearray(image)
    code = selector.assemble(len(rows),table)
    trial[selector.CODE:selector.CODE+len(code)] = code
    trial[table:end] = data
    return bytes(trial)


def run(root, emulator, rom, image, events):
    rows = [(int(key,16), int(value["start"],16)-relocation.BUS, int(value["end"],16)-relocation.BUS)
            for key,value in events.items()]
    pilot = sweep(root/"selector-pilot",emulator,rom,image,rows,selector.TABLE)
    # Exercise 593 sparse entries including 000 and BFF. Targets are synthetic
    # and deliberately distinct. Never execute them or export this image.
    rows = [(i*3071//592, 0x110000+i*16, 0x110001+i*16) for i in range(593)]
    # ED:C400 would cross into the 128-slot font at ED:D000.
    table = 0x2D6000
    trial = stress_image(rom, image, rows, table)
    stress = sweep(root/"selector-stress",emulator,rom,trial,rows,table)
    return dict(pilot=pilot, stress=stress)
