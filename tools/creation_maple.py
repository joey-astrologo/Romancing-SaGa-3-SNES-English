"""Proportional high-resolution keyboard and creation name fields."""
import struct
from . import batch, cartridge, creation_cedar, name_entry, regression as r
from .remaster import check

PROFILE=0x52950
REPLACEMENTS={PROFILE:"907bd876797a026059f158006109cf9e4d26f228751c2cbdc7d0627ad20391cf"}
LIVE=0x399E49
CODE=0x2F3280


def guard(image):
    native=r.rom_bytes()
    for start,end in ((0x58DD8,0x58E2E),(0x58ED8,0x58F24),(0x58F70,0x58FA5),
                      (0x5905A,0x59070),(0x598D2,0x59964)):
        check(image[start:end]==native[start:end],"Changed keyboard branch or caller")
    check(r.sha(image[0x58B32:0x58BDE])=="00e6d1af8d70b1889966efae02ff2fbf3ba1d869d9944f613b2962b9a1ff7073"
          and image[0x58ED3:0x58ED8]==bytes.fromhex("22 08 ed e6 ea"),"Missing Cedar keyboard")
    erase=name_entry.assemble("creation_cedar")
    check(image[creation_cedar.CODE:creation_cedar.CODE+len(erase)]==erase,"Changed stock erase")
    check(r.sha(image[name_entry.DATA:name_entry.DATA+162])==
          "d15b55a4785fa1f637865ebfdce5b63c90f86643b8c15d2789c6d0a109458a98","Changed keyboard grid")
    check(image[0x2D9C06:0x2D9C08]==b"\0\0","Unexpected menu palette")

    check(image[cartridge.TRIAL_MASKS:cartridge.TRIAL_MASKS+len(batch.MASKS)]==batch.MASKS and
          image[cartridge.FINAL_WIDTHS:cartridge.FINAL_WIDTHS+len(batch.WIDTHS)]==batch.WIDTHS,
          "Changed Bold tables")
    check(all(image[0x52D00+name_entry.CODES[c]]==batch.CODES[c]
              for c in name_entry.UPPER+name_entry.LOWER),"Changed keyboard codes")


def edits(image):
    guard(image)
    code=name_entry.assemble("creation_maple")
    check(len(code)<=512 and image[CODE:CODE+len(code)]==b"\xff"*len(code),"Keyboard storage unavailable")
    live=name_entry.assemble("creation_maple_keyboard")
    check(len(live)<=439 and image[LIVE:LIVE+len(live)]==b"\xff"*len(live),"Occupied live renderer")
    profile=bytearray(image[PROFILE:PROFILE+67])
    check(r.sha(profile)==REPLACEMENTS[PROFILE],"Changed profile path")
    # Preserve the first 19 bytes verbatim. Route both English callers
    # through the long call and its original saved status byte.
    profile[19:25]=bytes.fromhex("22 f0 33 ef 28 60")
    profile[42]=0xe8
    # A returned carry selects the proportional live row. Remaining kana
    # keep their original graphics. Blank the deleted cell in this case.
    motion=bytes.fromhex("22 49 9e f9 b0 22 ad 89 3d 18 69 07 85 06 a9 03 "
                         "85 08 a9 01 85 0c a0 fa 03 84 0e 20 4e d8 80 08")
    # Tile 03FA holds blank padding after every stock name. For edited
    # rows all eight cells come from the live upload, including the tail.
    changes={PROFILE:profile,0x58B8C:bytes.fromhex("fa 03"),
             0x58DD8:bytes.fromhex("22 50 9e f9 80 16"),
             0x58DE0:bytes.fromhex("22 50 9e f9 4c 2e 99"),
             0x58EEF:bytes.fromhex("fa 03"),
             0x58F70:bytes.fromhex("22 50 9e f9 80 16"),
             0x5906A:bytes.fromhex("20 e0 8d"),0x598DA:motion,CODE:code,LIVE:live}
    return sorted((p,bytes(v)) for p,v in changes.items())


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)
