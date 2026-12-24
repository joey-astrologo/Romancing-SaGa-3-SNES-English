"""Reviewed English exceptions for the Rev 1 item table. No remaster substitutions."""
from contextlib import closing
import sqlite3

from . import font, regression as r, sfc
from .remaster import check

# SFC spelling, chosen English, expected Unity English, SFC equipment record.
# The first entry is a weapon. The four following entries are armor.
EQUIPMENT = {
    64: ("獣人の槍","Therian Spear","Therian Spear","a4 22 7c ff"),
    147: ("ローレザー","Raw Leather","Four Leather","08 43 04 00 00 01 00 00 02"),
    167: ("なぞのスーツ","Mystery Suit","Mystery Suit","20 00 14 00 00 1d 00 00 0a"),
    172: ("ぼろぬの","Worn Cloth","Worn Cloth","05 00 05 00 00 02 00 00 00"),
    194: ("シューズ","Shoes","Three Juice","04 00 02 00 00 10 00 00 01"),
}
# Japanese phonetic hex IDs. Four of these IDs have different remaster names.
PLACEHOLDERS = {
    0xEE:"アイテムいいいい",0xF6:"アイテムえふろく",0xF7:"アイテムえふなな",
    0xF8:"アイテムえふはち",0xF9:"アイテムえふく",0xFA:"アイテムえふええ",
    0xFB:"アイテムえふびい",0xFC:"アイテムえふしい",0xFD:"アイテムえふでい",
}
REPLACEMENTS = {
    0xF6:("姫のくびかざり","Princess's Necklace"),0xF7:("導士の指輪","Mage Ring"),
    0xF8:("達人の指輪","Expert Ring"),0xF9:("極意の指輪","Master Ring"),
}


def review(db,rom):
    labels = {}
    for slot in (*EQUIPMENT,*PLACEHOLDERS):
        row = db.execute("""SELECT offset,raw,decoded,archive_ja,archive_en,unity_ja,unity_en,status
                            FROM slots WHERE category='items' AND slot=?""",(slot,)).fetchone()
        check(row is not None,f"Missing item {slot}")
        pos,raw,decoded,*source = row
        check(pos==0x3D0280+slot*8 and raw==rom[pos:pos+8],f"Changed item record {slot}")
        if slot in EQUIPMENT:
            jp,en,unity,stats = EQUIPMENT[slot]
            if slot==64:
                expected = [jp,en,"ポールアクス",unity,"sources_disagree"]
                start = 0x3E0000+4*slot
            else:
                expected = [jp,None,jp,unity,"consistent"]
                start = 0x3E0180+9*(slot-96)
            record = bytes.fromhex(stats)
            check(rom[start:start+len(record)]==record,f"Changed equipment data {slot}")
        else:
            jp,en = PLACEHOLDERS[slot],f"Item {slot:02X}"
            if slot in REPLACEMENTS:
                ja,english = REPLACEMENTS[slot]
                expected = [ja,english,ja,english,"different"]
            else:
                expected = [None,None,jp,jp,"consistent"]
        check(decoded==jp and source==expected,f"Review item sources at {slot}")
        labels[slot] = en
    return labels


def additions(rom):
    """Return only the fourteen reviewed labels. FF is the empty slot."""
    check(r.sha(rom)==r.HASHES["japanese"],"Expected Japanese Rev 1")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        return review(db,rom)


def comparison(english):
    """Check the supplied v0.30 labels as optional editorial evidence only."""
    check(r.sha(english)==r.HASHES["english"],"Expected English v0.30")
    reviewed = {
        147:("Raw leather","62c10c666b016849"),167:("Mystery","4369b3553a0837f4"),
        172:("Worn cloth","506f69637246fb20"),194:("Shoes","c79ff004566f99ce"),
    }
    for slot,(_,digest) in reviewed.items():
        pos = 0x3D0280+slot*8
        codes = [int.from_bytes(token,"big") for token in sfc.tokenize(english[pos:pos+8])]
        pixels = {(i*16+x-1,y-1) for i,code in enumerate(codes) for x,y in font.glyph(english,code)}
        mask = bytes((x,y) in pixels for y in range(16) for x in range(128))
        check(r.sha(mask)[:16]==digest,f"Changed comparison lettering at {slot}")
    return {slot:text for slot,(text,_) in reviewed.items()}


if __name__=="__main__":
    print("Reviewed Rev 1 labels",additions(r.rom_bytes()))
    print("English v0.30 comparison",comparison(r.rom_bytes("english")))
