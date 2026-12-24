"""Additional Rev 1 operations for unedited archives only."""
from .remaster import check


def forms(rom):
    # Below $10, including $0F, the dispatcher loads a full pair.
    # It calls AF91, increments the script cursor twice, then calls B013.
    check(rom[0x1bc6:0x1c18]==bytes.fromhex(
        "a778c9209011c950b05938e9200a858d648ea68d7cd63a"
        "c220a778858de220c917f00cc918f008c919f004c910b023"
        "c220a0ffffad19d529ff00c9ff00f004eb4a4aa8a58d2091afe678e678e2202013b060"),
        "Changed low-pair dispatcher")
    # $3D reads an address, swaps bytes, loads bank $7E and masks to eight bits.
    check(rom[0x3b10:0x3b12]==b"\x7b\x33" and
          rom[0x337b:0x33ac]==bytes.fromhex(
              "a97e858fc220e678a778e678eb858da78d29ff008590200335"
              "ad29bb8d6dd5ad2bbb8d6fd5ad2dbb8d71d5a006004c4532"),
          "Changed byte substitution")
    # $47 reads an existing value and jumps to the single-byte advance.
    check(rom[0x3b24:0x3b26]==b"\x47\x30" and
          rom[0x3047:0x3051]==bytes.fromhex("ad00ef22a006ff4c7a1c") and
          rom[0x1c7a:0x1c7e]==bytes.fromhex("c220e678"),"Changed single-byte operation")
    return {0x0f:"B",0x3d:">H",0x47:""}
