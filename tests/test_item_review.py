"""Independent inventory review decisions and refusal to import new remaster items."""
from contextlib import closing
import sqlite3
import unittest

from tools import item_review as review, regression as r


class ItemReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()

    def test_equipment_and_placeholders(self):
        expected = {64:"Therian Spear",147:"Raw Leather",167:"Mystery Suit",172:"Worn Cloth",
                    194:"Shoes",238:"Item EE",**{i:f"Item {i:02X}" for i in range(246,254)}}
        self.assertEqual(review.additions(self.rom),expected)

    def test_reject_changed_stats_and_unreviewed_sources(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("ATTACH DATABASE ? AS src",((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",))
            db.execute("CREATE TABLE slots AS SELECT * FROM src.slots WHERE category='items'")
            altered = bytearray(self.rom)
            altered[0x3E03FF] ^= 1
            with self.assertRaisesRegex(ValueError,"equipment data 167"):
                review.review(db,altered)
            db.execute("UPDATE slots SET unity_en='Ring' WHERE slot=246")
            with self.assertRaisesRegex(ValueError,"sources at 246"):
                review.review(db,self.rom)

    def test_comparison_requires_the_reference_image(self):
        with self.assertRaisesRegex(ValueError,"English v0.30"):
            review.comparison(self.rom)
        with self.assertRaisesRegex(ValueError,"Japanese Rev 1"):
            review.additions(b"")
