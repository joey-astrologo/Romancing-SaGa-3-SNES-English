"""A second bank of high-resolution Bold menu cells for the party menus."""
from . import shop_prompts
from .remaster import check

CODE = 0x5FFA3
TABLE = 0x17EE10


def edits(image):
    # Reuse the tested shop reader, changing only the pointer table and the
    # tile bank. Callers save P and X and set X to the table-relative offset.
    original = shop_prompts.assemble()[12:]
    check(len(original)==91 and image[0x5F96C:0x5F9C7]==original,"Changed menu reader")
    code = original.replace(bytes.fromhex("bf 00 a4 d6"),bytes.fromhex("bf 10 ee d7"))
    code = code.replace(bytes.fromhex("a9 d6 85 7a"),bytes.fromhex("a9 d7 85 7a"))
    check(code.count(b"\xd7")==2 and image[CODE:CODE+len(code)]==b"\xff"*len(code),
          "Changed menu operands or occupied storage")
    return [(CODE,code)]
