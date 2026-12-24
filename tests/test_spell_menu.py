"""Source mapping, packed high-resolution tiles and field spell replay guards."""
from contextlib import closing
import sqlite3
import struct
import unittest

from PIL import Image

from tools import field_build, field_menu, spell_menu as t


class SpellMenu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = field_build.build()[1]

    def test_squall_is_not_the_same_numeric_id(self):
        with closing(sqlite3.connect((t.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            row = db.execute("""SELECT name_offset,name,archive_ja,remaster_id,archive_en,
                help_slot,help_offset,description,en FROM skill_review WHERE skill=191""").fetchone()
        self.assertEqual(row,(0x3D2F36,"スコール","スコール",192,"Squall",136,0x3D6E68,
                              "雨で敵全体を攻撃","[Attack/Near/All Foes] Damage enemies with heavy rainfall."))

    def test_field_placements(self):
        trial = t.apply(self.base)
        self.assertEqual(t.r.sha(trial),"863b2c911b2cf1d8bc1d89981917a2b1be99e4f71c9238e58ee89d5c40b25b22")
        spans = t.edits(self.base)
        self.assertEqual([(pos,len(data)) for pos,data in spans],
                         [(0x52FD1,47),(0x5D7A3,3),(0x5DDA0,3),(0x17F3A8,356)])
        table = field_menu.pack(field_menu.formations(self.base))[0]
        self.assertEqual(trial[t.menu_cells.TABLE:t.DATA],table)
        self.assertLessEqual(t.DATA+len(spans[-1][1]),field_menu.LAYOUT)
        self.assertEqual(trial[0x53000:0x5D7A3],self.base[0x53000:0x5D7A3])
        self.assertEqual(sum(trial)&65535,int.from_bytes(trial[0xFFDE:0xFFE0],"little"))

    def test_guards(self):
        for pos in (0x3D2F36,0x3D6E68,0x3E9582,0x3D6110,0x52F22,0x5FFA3,
                    t.RECORDS,t.DATA,0x5D7A3,0x5DDA0):
            altered = bytearray(self.base)
            altered[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                t.edits(altered)

    def test_records_and_packed_bold(self):
        records,table = t.pack()
        offset = 0
        for i,(ptr,count,text) in enumerate((t.NAME,t.HELP)):
            self.assertEqual(struct.unpack_from("<HBHH",records,7*i),
                             (ptr,count,t.DATA-t.menu_cells.TABLE+offset,0))
            points = set()
            for j in range(count):
                start = struct.unpack_from("<H",table,offset)[0]-(t.DATA&65535)
                self.assertTrue(36<=start<=len(table)-32)
                offset += 2
                for y in range(16):
                    for x in range(16):
                        if table[start+(y//8)*16+(x//8)*8+y%8]&(128>>(x%8)):
                            points.add((16*j+x,y))
            self.assertEqual(points,t.latin.compose(text,t.batch.FONT)[0])
        self.assertEqual(offset,36)

    def test_replay_contract(self):
        trace,calls = t.expected()
        self.assertEqual([x for x in trace if " help " in x],
                         ["14110 help BF","14190 help BF","15241 help 6E"])
        self.assertEqual(calls[:3],[(0,10,"Squall"),(0,8,t.HELP[2]),(0,8,t.HELP[2])])
        self.assertEqual(calls[3],(0,10,"Sweep"))
        self.assertEqual(calls[-1][0],640)
        a = Image.new("RGB",(512,448),"white")
        t.verify_screen(a,a,"Julian")
        b = a.copy()
        b.putpixel((320,320),(0,0,0))
        with self.assertRaisesRegex(ValueError,"screen"):
            t.verify_screen(a,b,"Julian")
        with self.assertRaisesRegex(ValueError,"Squall pixels"):
            t.verify_screen(a,b,"Thomas")
