"""Outcome flags, icon palettes, changed graphics and failure cases."""
import unittest

from tools import popup_outcomes as outcomes, regression as r


class PopupOutcomes(unittest.TestCase):
    def test_learning_and_equipped_are_distinct(self):
        rows = ["11002 evade E8","11002 roll 24 00","11050 slot 22BA","11050 result 0400",
                "11110 flags B6FF 00","11111 flags B732 00","11111 flags B73C 00",
                "11111 flags B76F 00","11111 flags B7A2 00","11112 flags B7D5 00",
                "11114 final E8 FF 00 00 00"]
        outcomes.verify_trace("learn",rows)
        for bad in [rows[1:],rows[:-1],rows[:-1]+["11111 glyph 0A",rows[-1]],
                    rows[:4]+["11110 flags B6FF 40"]+rows[5:]]:
            with self.assertRaises(ValueError):
                outcomes.verify_trace("learn",bad)
        with self.assertRaises(ValueError):
            outcomes.verify_trace("equipped",rows)

    def test_stars_share_tiles_but_use_different_colors(self):
        rom = r.rom_bytes()
        data = bytearray(5152)
        data[1056:3104] = rom[0x26F200:0x26FA00]
        data[800:808] = bytes.fromhex("E5 1C DE 6B C6 18 B7 02")
        data[928:936] = bytes.fromhex("18 20 DE 6B C6 18 1F 00")
        data[8:12] = bytes((164,117,0x22,0x20))
        yellow,index = outcomes.frame("paralysis",11084,data,rom)
        self.assertEqual(index,0x22)
        self.assertIn((189,173,0),yellow.values())
        with self.assertRaises(ValueError):
            outcomes.frame("mesmerize",11255,data,rom)
        data[11] = 0x28
        red,_ = outcomes.frame("mesmerize",11255,data,rom)
        self.assertEqual(yellow.keys(),red.keys())
        self.assertIn((255,0,0),red.values())
        data[1056] ^= 4
        with self.assertRaises(ValueError):
            outcomes.frame("mesmerize",11255,data,rom)

    def test_hidden_or_clipped_label(self):
        with self.assertRaises(ValueError):
            outcomes.frame("slash",12936,bytes(5152),bytes())
        data = bytearray(5152)
        data[1056] = 0x80
        with self.assertRaises(ValueError):
            outcomes.sprite(data,(2,-1,10,0,0x20,0),{})
        with self.assertRaises(ValueError):
            outcomes.sprite(data,(2,10,10,0,0xA0,0),{})

    def test_two_misses_and_timing(self):
        base = bytes(5152)
        trial = bytearray(base)
        trial[1056+32*0x65] = 0xFF
        tiles = {0x65:bytes([255])+bytes(31)}
        for tick in (11212,11246):
            outcomes.compare("mist_en",tick,base,trial,tiles)
        for tick in (11211,11247):
            with self.assertRaises(ValueError):
                outcomes.compare("mist_en",tick,base,trial,tiles)
        trial[70] ^= 2
        with self.assertRaises(ValueError):
            outcomes.compare("mist_en",11230,base,trial,tiles)

    def test_gallery_frame_ranges(self):
        self.assertEqual(sum(s.last-s.first+1 for s in outcomes.CASES.values()),1237)
        for _,_,panel in outcomes.PANELS:
            for case,t,_ in panel:
                spec = outcomes.CASES[case]
                self.assertTrue(spec.first<=t<=spec.last)


if __name__=="__main__":
    unittest.main()
