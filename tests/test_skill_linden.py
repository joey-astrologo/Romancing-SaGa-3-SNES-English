"""The Skills regression keeps forced ID artifacts separate from valid costs."""
import unittest

from tools import skill_linden as m


class SkillCosts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=m.r.rom_bytes()
        cls.rows,cls.pages=m.expected(cls.rom)

    def test_hit_and_miss_return_paths(self):
        entries=m.categories(self.rom)
        self.assertEqual([entries[k] for k in m.NATURAL[:3]],[(1,21),(1,23),(6,92)])
        self.assertFalse({39,148,149}.intersection(entries))
        self.assertEqual([self.rom[0x3E0F0D+14*k] for k in (39,148,149)],[7,0,0])
        self.assertEqual(sum(" C546EE " in row for row in self.rows),8)
        self.assertEqual(sum(" C54719 " in row for row in self.rows),38)
        self.assertIn("14103 C546EE 0 148 144 0 0010 01A6 C54460",self.rows)
        self.assertIn("14103 C546EE 1 149 14 144 0010 01A6 C5F75F",self.rows)

    def test_swapping_names_keeps_artifact_in_first_slot(self):
        self.assertEqual(self.pages["forced"],self.pages["swapped"])
        self.assertEqual(self.pages["forced"][:2],[144,14])
        self.assertEqual(self.pages["power"][0],144)
        self.assertEqual(self.pages["single"][-3:],[0,0,0])
        self.assertEqual(self.pages["natural"],[0,2,0]+[None]*5)
        self.assertEqual(self.pages["natural"],self.pages["restored"])

    def test_unclamped_tens_and_blank_tens(self):
        self.assertEqual(m.glyphs(144),(14,4))
        self.assertEqual(m.packet(0,144),(
            bytes.fromhex("ed4c 02 3a20 3c20 1220 1420"),bytes.fromhex("3a20 1220 3c20 1420")))
        self.assertEqual(m.packet(1,14)[0],bytes.fromhex("2d4d 02 0620 0820 1220 1420"))
        self.assertEqual(self.pages["double"][:2],[12,10])
        self.assertEqual(self.pages["single"][:2],[4,4])
        self.assertEqual(m.packet(0,4)[1],bytes.fromhex("0020 1220 0020 1420"))
        self.assertEqual(m.packet(1,4)[1],m.packet(0,4)[1])
        self.assertNotEqual(m.packet(0,None),m.packet(0,0))

    def test_stock_trace_and_tiles(self):
        # Recorded on Japanese Rev 1. Remove trailing spaces on rows
        # without a queued transfer before comparing.
        self.assertEqual(len(self.rows),282)
        self.assertEqual(m.r.sha(("\n".join(self.rows)+"\n").encode()),
                         "5f01d22e0e0bde9ae404baeb048439b5cc857bdaa1fb24c110cb52859ccf8e12")
        tiles=b"".join(m.packet(j,v)[1] for page in self.pages.values() for j,v in enumerate(page))
        self.assertEqual(m.r.sha(tiles),"d1903db946b7aac42bdb967ed6b1558716f8ec6665ef6f1485494f981d124914")

    def test_modified_sources_rejected(self):
        for pos in (0x5445D,0x546EE,0x548CE,0x5CBA8,0x5F744,0x3E3801,0x3E0F0D+14*19):
            cart=bytearray(self.rom)
            cart[pos]^=1
            with self.subTest(offset=pos),self.assertRaisesRegex(ValueError,"Changed Skills data"):
                m.categories(cart)
