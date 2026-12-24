"""Table-driven event selection for the two-scene cartridge trial."""
from pathlib import Path
import struct
import subprocess
import tempfile

from . import relocation, sfc
from .remaster import check

CODE = 0x3A58E0
TABLE = 0x3A5E20
ROW = struct.Struct("<HHBH")
COUNT = 3 * 1024


def encode(rows):
    """Sort file offsets by event number and store same-bank CPU bounds."""
    check(0 < len(rows) <= COUNT, "Invalid event count")
    data = bytearray()
    previous = -1
    for number, start, end in sorted(rows):
        check(0 <= number < COUNT and number > previous, "Invalid or duplicate event ID")
        check(0 <= start < end < 0x400000 and start >> 16 == end >> 16,
              "Invalid event bounds")
        data.extend(ROW.pack(number, start & 65535, (relocation.BUS + start) >> 16, end & 65535))
        previous = number
    return bytes(data)


def assemble(count, table):
    check(0 < count <= COUNT and 0 <= table < 0x400000 and
          table >> 16 == (table + count*ROW.size - 1) >> 16, "Invalid table placement")
    source = Path(__file__).resolve().parents[1]/"asm"/"selector.asm"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\nselector.o\n")
        subprocess.run(["wla-65816", "-D", f"Origin={CODE & 65535}", "-D", f"Count={count}",
                        "-D", f"Entries={relocation.BUS + table}", "-o", "selector.o", source],
                       cwd=path, check=True)
        subprocess.run(["wlalink", "-b", "link", "selector.bin"], cwd=path, check=True)
        return (path/"selector.bin").read_bytes()


def install(rom, edits, rows, *, reserved=()):
    """Replace the fixed selector edits. Limit placement to measured bank FA padding."""
    data = encode(rows)
    code = assemble(len(rows), TABLE)
    pool = relocation.banks(rom)["3A"]
    limit = pool["end"] + pool["ff_bytes"]
    check(pool["end"] <= CODE < CODE + len(code) <= TABLE < TABLE + len(data) <= limit,
          "Selector outside bank FA padding")
    check(edits[0][0] == relocation.HOOK and edits[1][0] == relocation.CODE, "Missing fixed selector")
    for pos, blob in ((CODE, code), (TABLE, data)):
        check(all(pos+len(blob) <= start or end <= pos for start,end in reserved),
              "Selector overlaps reserved space")
        check(all(start+len(payload) <= pos or pos+len(blob) <= start for start,payload in edits[2:]),
              "Selector overlaps cartridge data")
    edits[:2] = [(relocation.HOOK, b"\x22" + (relocation.BUS + CODE).to_bytes(3,"little")),
                 (CODE, code), (TABLE, data)]
    return len(code)


def verify(rom, image, rows, *, table=None):
    """Resolve every ID independently from the serialized table and original pointers."""
    if table is None:
        table = TABLE
    expected = {number:(start,end) for number,start,end in rows}
    data = image[table:table+ROW.size*len(rows)]
    decoded = {}
    previous = -1
    for number, low, bank, high in ROW.iter_unpack(data):
        check(previous < number < COUNT, "Unsorted table")
        base = (bank-0xC0) << 16
        decoded[number] = (base+low,base+high)
        previous = number
    check(decoded == expected, "Wrong event directory")
    check(len(expected) == len(rows), "Duplicate event")
    ranges = [(number,*decoded.get(number,(start,end)))
              for number,_,start,end in sfc.event_ranges(image)]
    check(ranges == [(number,*expected.get(number,(start,end)))
                     for number,_,start,end in sfc.event_ranges(rom)] and len(ranges)==COUNT,
          "Incorrect event resolution")
    return dict(address=f"{relocation.BUS+table:06X}", size=len(data), entries=len(rows),
                lookups=len(ranges), unchanged=len(ranges)-len(decoded))
