"""Reuse the target selector's Faye and Lobo glyphs on their forest turns."""
from . import enemy_willow, name_entry, regression as r, target_grove
from .remaster import check

REPLACEMENTS={enemy_willow.CODE:"bbf8dc574b061e8bd0b62f1b9bcc82d7d1c1dfe5ebc401a7cb79584d29f11b8c"}
SEGMENTS=((0x3fecb6,64),(0x23cfb4,73),(0x3e9fb7,56),(0x16b1b8,55))


def edits(image):
    check(r.sha(image[0x2c96f:0x2c9e7])=="64fd572ed24b542a70290745a34dd9d2a25304c76e7d00cdec2414197387bcba"
          and r.sha(image[0x3eaada:0x3eab45])=="02dcc956eb017d66dbbad964a51cfeb496438023be3f5fbcb0d471902cfe5e49",
          "Changed native attacker path")
    check(image[0x3d1200:0x3d1208]==bytes.fromhex("9d b2 83 50 50 50 50 50") and
          image[0x3d0b80:0x3d0b88]==bytes.fromhex("20 d9 23 93 50 50 50 50"),"Changed enemy source")
    data=target_grove.DATA
    check(r.sha(image[data:data+384])=="13248494e927a6d04ce3ec9becf71af413b06decdb5a827d0574004b96703d95",
          "Changed target graphics")
    pos=enemy_willow.CODE
    original=image[pos:pos+211]
    check(r.sha(original)==REPLACEMENTS[pos] and original==name_entry.assemble("enemy_willow"),
          "Changed boss dispatch")
    code=name_entry.assemble("enemy_spruce")
    check(code[0x32e:]==bytes.fromhex("ca d0 fd ab 7a fa 68 28 6b") and code[10:26]==original[10:26],
          "Changed common return or native fallback")
    edits=[(pos,original[:10]+bytes.fromhex("5c b6 ec ff")+original[14:])]
    for i,(address,size) in enumerate(SEGMENTS):
        part=code[i*256:i*256+256]
        check(len(part)>=size and not any(part[size:]),"Attacker segment overflow")
        check(image[address:address+size]==b"\xff"*size,"Occupied attacker segment")
        edits.append((address,part[:size]))
    return edits
