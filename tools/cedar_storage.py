"""Check the discarded high bytes at the ends of Grove's two setup tables."""
from . import linked_check, regression as r
from .remaster import check

RANGES = [(0x26ed08,0x26ed09),(0x399e48,0x399e49)]
READS = [(605,0xf99e48),(693,0xe6ed08)]


def capture(root,parent,trial):
    for key,cart in (("grove",parent),("cedar",trial)):
        linked_check.replay(root,key,cart[1],return_event=0x4c0,fixture="passages",
                            last=850,watch_ranges=RANGES)
        (root/key/"sha256.txt").write_text(r.sha(cart[1]))


def verify(root,parent,trial):
    for key,cart,high in (("grove",parent,"FF"),("cedar",trial,"A0")):
        folder = root/key
        image = cart[1]
        check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Wrong setup cartridge")
        check((folder/"ranges.tsv").read_text().splitlines()==[f"{a:06X} {b:06X}" for a,b in RANGES]
              and (folder/"access.tsv").read_text().splitlines()==[f"{t} {a:06X}" for t,a in READS],
              "Unexpected setup table access")
        # LDA long,X / AND #$00ff / STA $2b28,Y. Both index and
        # accumulator are 16-bit on either side of the immediate AND.
        for pos,source in ((0x26e2ec,0xf999e8),(0x26e32f,0xe6e888)):
            code = b"\xbf"+source.to_bytes(3,"little")+bytes.fromhex("29 ff 00 99 28 2b")
            check(image[pos:pos+len(code)]==code,"Changed setup mask or store")
        check(image[0x399e47:0x399e49]==bytes.fromhex("00 FF") and
              image[0x26ed07:0x26ed09]==bytes.fromhex("00 "+high),"Wrong setup boundary bytes")
        check((folder/"edges.tsv").read_text().splitlines()==[
            "605 E6E2F0 045F 037E FF00 00","605 E6E2F3 045F 037E 0000 00",
            f"693 E6E333 047F 08FE {high}00 00","693 E6E336 047F 08FE 0000 00"],
            "Changed setup word before or after masking")
        check(r.read_trace(folder)[-1]==(850,"done","7"),"Truncated setup probe")
    return READS
