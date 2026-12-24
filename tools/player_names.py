"""Integrate keyboard, slot labels and combat in the playable English preview."""
from . import battle_names, camp_guard, latest, name_entry, regression as r, relocation, tomahawk
from .remaster import check


def keyboard_edits(rom, *, proportional=True):
    edits = dict(name_entry.edits(rom,proportional=proportional))
    code = name_entry.assemble("player_names")
    check(len(code)<=0xB0 and rom[0x52950:0x52950+len(code)]==b"\xff"*len(code),
          "No space for profile and slot code")
    check(edits[0x595D4]==bytes.fromhex("20 80 28") and
          rom[0x5CE33:0x5CE36]==bytes.fromhex("20 2D DE") and
          rom[0x58E2E:0x58E33]==bytes.fromhex("AD 89 3D C9 08"),"Changed name calls")
    edits.update({0x52950:code,0x595D4:bytes.fromhex("20 50 29"),
                  0x5CE33:bytes.fromhex("20 70 29"),0x58E2E:bytes.fromhex("20 80 29")})
    return sorted(edits.items())


def build(parent=None, *, proportional=True, battle=True):
    rom,base,audit,*rest = parent or camp_guard.build()
    check(r.sha(base)==audit["sha256"] and audit.get("camp")==61099,"Changed preview parent")
    end = int(audit["events"]["401"]["end"],16)-relocation.BUS
    edits = keyboard_edits(rom,proportional=proportional)
    check(all(base[pos:pos+len(data)]==rom[pos:pos+len(data)] for pos,data in edits),
          "Overlapping name storage or call")
    edits.extend(tomahawk.edits(base))
    if proportional:
        check(base[0x3A5B10:0x3A5B1A]==bytes.fromhex("A5 7A C9 7E D0 7A A5 77 C9 01"),
              "Unexpected name dispatch")
        extra = name_entry.assemble("player_dialogue")
        check(base[0x6A390:0x6A390+len(extra)]==b"\xff"*len(extra),"Occupied name dispatch")
        edits = [(pos,data) for pos,data in edits if pos!=0x3F2001]
        edits.append((0x6A390,extra))
        if battle:
            edits.extend(battle_names.edits(name_entry.apply(rom,base)))
        # Update only the four-byte test inside the parent's audited font span.
        base = base[:0x3A5B16]+bytes.fromhex("5C 90 A3 C6")+base[0x3A5B1A:]
    for entry in audit["spans"]:
        pos = int(entry["offset"],16)
        if pos!=relocation.HEADER:
            edits.append((pos,base[pos:pos+entry["size"]]))
    image,delta = relocation.apply(rom,edits,end)
    if proportional:
        check(image[0x3A5B16:0x3A5B1A]==bytes.fromhex("5C 90 A3 C6")
              and image[0x3F2001:0x3F2006]==rom[0x3F2001:0x3F2006],
              "Missing WRAM dispatch or changed Japanese glyph loop")
    report = dict(audit,player_parent=audit["sha256"])
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Names IPS failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,*rest
