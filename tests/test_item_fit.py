"""Fixed-slot storage and Bold menu geometry use different units."""
from contextlib import closing
import sqlite3
import unittest

from PIL import Image

from tools import item_fit as audit, regression as r


class ItemFit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.report = audit.scan(db,cls.rom)
        cls.rows = cls.report["items"]

    def test_sources_stay_separate(self):
        self.assertEqual(self.report["summary"]["sources"],
                         {"both":241,"unity":5,"review":5,"unsupported":5})
        for source,expected in (("review",[64,246,247,248,249]),("unity",[147,167,172,194,255]),
                                ("unsupported",[238,250,251,252,253])):
            self.assertEqual([row["slot"] for row in self.rows if row["source"]==source],expected)
        for i in [64,238,*range(246,254)]:
            self.assertNotIn("ink_px",self.rows[i])
        self.assertEqual(self.rows[64]["archive"],self.rows[64]["unity"])
        self.assertEqual(self.rows[64]["status"],"sources_disagree")
        self.assertNotIn("ink_px",audit.measure(0,0,"consistent","A","B"))
        self.assertNotIn("ink_px",audit.measure(0,0,"consistent",None,None))

    def test_storage_and_width(self):
        measured = [row for row in self.rows if "ink_px" in row]
        self.assertEqual(len(measured),246)
        self.assertEqual(self.report["summary"]["distinct"],234)
        self.assertEqual(self.report["summary"]["beyond_slot_if_single_byte"],210)
        self.assertEqual(self.report["slot_bytes"],8)
        self.assertIsNone(self.report["inventory_limit_px"])
        self.assertIsNone(self.report["equipment_limit_px"])
        self.assertEqual([row["slot"] for row in measured if row["ink_px"]>96],[17,86,106])
        self.assertEqual(max((row["ink_px"],row["slot"]) for row in measured),(103,86))
        self.assertTrue(all(row["ink_px"]+2==row["outlined_px"] for row in measured))
        self.assertEqual(self.rows[30]["offset"],"3D0370")
        self.assertEqual(self.rows[30]["ink_px"],49)
        self.assertEqual(self.rows[30]["name"],"Hand Axe")

    def test_mismatched_rom(self):
        altered = bytearray(self.rom)
        altered[0x3D0370] ^= 1
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            with self.assertRaisesRegex(ValueError,"Stale item slot 30"):
                audit.scan(db,altered)

    def test_battle_frame_excludes_borders(self):
        frame = Image.new("RGB",(256,224),(24,24,24))
        for x in (25,113):
            frame.paste((222,222,222),(x,33,x+4,45))
        self.assertEqual(audit.interior(frame),(30,112))
        frame.putpixel((112,41),(222,222,222))
        with self.assertRaisesRegex(ValueError,"frame changed"):
            audit.interior(frame)
