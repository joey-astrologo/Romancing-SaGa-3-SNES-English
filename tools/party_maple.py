"""Proportional Bold for high-resolution party, file and confirmation names."""
import struct
from . import creation_vale, name_entry, party_names, regression as r, shop_prompts
from .remaster import check

CODE=0x2f3b40
REPLACEMENTS={party_names.CODE:"1cb3cdea20198181b46cea032ace9e558c3971f09a400d1953f7321220e7712c"}


def edits(image):
    old = name_entry.assemble("party_names")
    check(r.sha(old)==REPLACEMENTS[party_names.CODE] and
          image[party_names.CODE:party_names.CODE+len(old)]==old,"Changed party reader")
    code = bytearray(old)
    check(code[0x54:0x59]==bytes.fromhex("20 00 29 80 03"),"Missing English fallback")
    code[0x20:0x40] = bytes.fromhex("22 40 3b ef 80 36").ljust(32,b"\0")
    # Route an English custom slot to a long call via spare bytes at 2A90.
    code[0x54:0x57] = bytes.fromhex("20 90 2a")
    code[0x60:0x65] = bytes.fromhex("22 80 32 ef 60")
    masks=b"".join(shop_prompts.cell_data(name,4,0) for name in party_names.NAMES)
    check(image[creation_vale.DATA:]==masks,"Changed default player graphics")
    data=name_entry.assemble("party_maple")
    check(len(data)<=320 and image[CODE:CODE+len(data)]==b"\xff"*len(data),"Occupied player renderer")
    check(image[0x5ceee:0x5cef5]==bytes.fromhex("64 0e 64 0f 20 5d e1")
          and image[0x5e15d:0x5e1ac]==r.rom_bytes()[0x5e15d:0x5e1ac]
          and data[96:101]==bytes.fromhex("64 0f 08 a2 00"),"Unexpected slot palette call")
    return [(party_names.CODE,bytes(code)),(0x5cef0,bytes.fromhex("22 a0 3b ef ea")),(CODE,data)]


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    total=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,total^65535,total)
    return bytes(out)
