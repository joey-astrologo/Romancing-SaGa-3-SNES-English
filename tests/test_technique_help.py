"""Guard Khalid's menu, defensive fallback and two spoken techniques."""
from contextlib import closing
import sqlite3
import struct
import unittest

from PIL import Image

from tools import technique_help as t, player_names


class TechniqueHelp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = player_names.build()[1]
        cls.image = t.apply(cls.base)

    def test_skill_database_links(self):
        with closing(sqlite3.connect((t.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            rows = db.execute("""SELECT skill,name,archive_ja,archive_en,help_slot,help_offset
                FROM skill_review WHERE skill IN (15,17,30,110) ORDER BY skill""").fetchall()
        self.assertEqual(rows,[
            (15,"パリイ","パリイ","Parry",12,0x3D62B6),
            (17,"かすみ二段","かすみ二段","Artful Slash",14,0x3D62DC),
            (30,"デミルーン","デミルーン","Demilune",None,None),
            (110,"足ばらい","足払い","Sweep",73,0x3D6843)])

    def test_parent_and_nonoverlapping_edits(self):
        self.assertEqual(t.r.sha(self.base),t.NAMES)
        self.assertEqual(t.r.sha(self.image),"fd56bfcd7247220fce16ea4411c04e2ca5726d6c9fcef8d9bbd518599f914add")
        spans = t.edits(self.base)
        self.assertEqual(len(spans),7)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        self.assertEqual(self.image[0x16B900:0x16C000],self.base[0x16B900:0x16C000])
        self.assertEqual(self.image[0x3D0000:0x3F0000],self.base[0x3D0000:0x3F0000])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_guards_original_readers_and_demilune_sentinel(self):
        for pos,reason in ((0x5D7A3,"entry point"),(0x5DDA0,"entry point"),(0x2CC1A,"entry point"),
                           (t.tomahawk.MENU,"Tomahawk"),(0x3D2C0C,"technique name"),
                           (0x3E94C3+30,"lookup"),(0x3D62E9,"boundary"),
                           (t.MENU,"Occupied"),(t.TABLE,"Occupied"),(t.SPEECH,"Occupied")):
            with self.subTest(pos=pos):
                image = bytearray(self.base)
                image[pos] ^= 1
                with self.assertRaisesRegex(ValueError,reason):
                    t.edits(image)

    def test_deduplicated_tiles_decode_to_bold(self):
        records,data = t.pack()
        self.assertEqual(len(data),1758)
        self.assertLessEqual(t.TABLE+len(data),0x16B900)
        j = offset = 0
        for entries in (t.LABELS,t.HELP):
            for source,count,text in entries:
                ptr,length,index = struct.unpack_from("<HBH",records,j)
                j += 5
                self.assertEqual((ptr,length,index),(source,count,0xE00+offset))
                points = set()
                for n in range(count):
                    start = struct.unpack_from("<H",data,offset)[0]-0xB200
                    offset += 2
                    self.assertTrue(158<=start<=len(data)-32)
                    for x in range(16):
                        for y in range(16):
                            if data[start+16*(y//8)+8*(x//8)+y%8]&(128>>(x%8)):
                                points.add((16*n+x,y))
                self.assertEqual(points,t.latin.compose(text,t.batch.FONT)[0])
            self.assertEqual(records[j:j+2],bytes(2))
            j += 2
        self.assertEqual(j,len(records))

    def test_demilune_is_diagnostic_only_in_menu(self):
        ordinary,calls = t.expected_menu(False)
        forced,fewer = t.expected_menu(True)
        self.assertIn("13920 skill 6E",ordinary)
        self.assertEqual(forced[0],"13610 slot F239 6E 1E")
        self.assertEqual([row for row in forced if row.startswith("13920")],["13920 skill 1E"])
        self.assertEqual((len(calls),len(fewer)),(9,7))

    def test_spoken_masks_exclude_the_native_exclamation_mark(self):
        for label,count in (("Artful Slash",314),("Demilune",247)):
            a = Image.new("RGB",(256,224),"white")
            b = a.copy()
            raw = t.speech(label)
            for x in range(80):
                for y in range(16):
                    i = 160*(y//8)+16*(x//8)+2*(y%8)
                    self.assertEqual(raw[i]^raw[i+1],255)
                    if raw[i]&(128>>(x%8)):
                        b.putpixel((96+x,103+y),(24,24,24))
            self.assertEqual(t.verify_bubble(a,b,label),count)
            b.putpixel((176,106),(24,24,24))
            with self.assertRaisesRegex(ValueError,"punctuation"):
                t.verify_bubble(a,b,label)

    def test_parry_timing_and_wp(self):
        rows = [f"{n} status 04 0F {'FF' if n<10570 else '8B'} 26 {74 if n<11780 else 0} 88"
                for n in range(10550,12001,10)]
        self.assertEqual(t.verify_combat(rows,"parry"),146)
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            t.verify_combat(rows[1:],"parry")
        with self.assertRaisesRegex(ValueError,"timing"):
            t.verify_combat(rows+["11370 C2CC1A FD2856 0D0E 7"],"parry")
        rows[-1] = rows[-1].replace(" 26 "," 25 ")
        with self.assertRaisesRegex(ValueError,"WP"):
            t.verify_combat(rows,"parry")
