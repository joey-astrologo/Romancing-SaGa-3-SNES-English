"""Check direct event lookup in an experimental ExHiROM cartridge."""
import struct

from . import directory_trial as directory, event_bank, multibank, name_entry
from . import regression as r, selector, selector_probe
from .remaster import check

SLOT = struct.Struct("<HBH")
SIZE = selector.COUNT*SLOT.size


def table(rows,spans):
    """Use zero-bank fallbacks for absent entries, including empty native events."""
    encoded = selector.encode(rows)
    data = bytearray(SIZE)
    for n,lo,bank,hi in selector.ROW.iter_unpack(encoded):
        if n in spans:
            check(spans[n]==(bank<<16|lo,bank<<16|hi),"Changed source for expanded event")
            bank = event_bank.BANK>>16
        SLOT.pack_into(data,n*SLOT.size,lo,bank,hi)
    check(set(spans)<={n for n,_,_ in rows},"Missing expanded script")
    return data


def install(image,rows,spans,*,align=False,align_miss=False):
    cart = bytearray(image)
    data = table(rows,spans)
    check(not (align and align_miss),"Conflicting selector treatments")
    flags=("AlignHit",) if align else ("AlignMiss",) if align_miss else ()
    code = name_entry.assemble("event_direct",defines=flags)
    length = len(multibank.assemble("indexed",len(rows)))
    check(len(cart)==2*directory.SIZE and len(code)<=length and
          directory.TABLE+len(data)<=event_bank.BITMAP,"Direct lookup overflow")
    cart[selector.CODE:selector.CODE+length] = code.ljust(length,b"\xff")
    cart[directory.TABLE:directory.TABLE+SIZE] = data
    # Remove the unused sparse index as well as the former seven-byte records.
    cart[multibank.INDEX:multibank.INDEX+384] = b"\xff"*384
    checksum = sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Direct checksum drift")
    return bytes(cart)


def relocate(trial,*,expected=event_bank.PARENT):
    image,spans,moving = event_bank.relocate(trial,expected=expected)
    return install(image,trial[4],spans),spans,moving


def stress_rows():
    # No event execution on this fixture. Give each ID a distinct destination.
    return [(n,0x110000+n*16,0x110001+n*16+n%13) for n in range(selector.COUNT)]


def replay(root,trial,*,expected=event_bank.PARENT):
    cart,_,_ = relocate(trial,expected=expected)
    event_bank.capture(root,trial,cart,direct=True)
    stress = root/"stress"
    stress.mkdir()
    rows = stress_rows()
    directory.sweep(stress,install(cart,rows,{}),rows,direct=True)


def verify(root,trial,reference,*,expected=event_bank.PARENT,version="harbor"):
    cart,spans,moving = relocate(trial,expected=expected)
    report = event_bank.compare(root,trial,reference,cart,spans,moving,expected=expected,version=version)
    rows = stress_rows()
    folder = root/"stress/selector"
    check((folder/"sha256.txt").read_text()==r.sha(install(cart,rows,{})),"Wrong stress ROM")
    report["full"] = selector_probe.verify(trial[0],rows,(folder/"lookups.tsv").read_text())
    check(report["full"]["hits"]==selector.COUNT and
          report["selector"]["max_probes"]==report["full"]["max_probes"]==1,"Expected one lookup per ID")
    report["table_bytes"] = SIZE
    return report
