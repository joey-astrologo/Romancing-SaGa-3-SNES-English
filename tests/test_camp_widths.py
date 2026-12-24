"""Every English name width offset receives an assisted in-game comparison."""
import unittest
from unittest.mock import patch

from tools import camp_widths as a


class CampWidths(unittest.TestCase):
    def test_keyboard_cases(self):
        self.assertEqual(sorted(a.width(text)%16 for text in a.CASES),list(range(16)))
        self.assertEqual(min(map(a.width,a.CASES)),5)
        self.assertEqual(max(map(a.width,a.CASES)),72)
        self.assertEqual(a.width("Ed,"),16)
        self.assertEqual(a.width("Ori"),16)
        for text in a.CASES:
            self.assertEqual(len(a.encoded(text)),8)
            self.assertGreaterEqual(a.encoded(text)[0],0xe6)
        for bad in ("","i","TooManyWs","A.","A B","Zoë"):
            with self.assertRaises(ValueError):
                a.encoded(bad)

    def test_wrong_gap_and_clipping_rejected(self):
        for pc in a.CALLS:
            sentence=a.spacing.ROWS[pc][-1].format("Zz")
            expected=a.names.glyphs(sentence)
            with patch.object(a.names,"line_mask",return_value=expected):
                row=a.ink(a.ROOT,"Zz",pc)
                self.assertEqual(row["gap"],5)
            shifted={(x+int(x>=row["right"]),y) for x,y in expected}
            for bad in (shifted,expected-{max(expected)}):
                with patch.object(a.names,"line_mask",return_value=bad),self.assertRaises(ValueError):
                    a.ink(a.ROOT,"Zz",pc)

    @unittest.skipUnless((a.ROOT/"local/results.json").exists(),"Private width recordings required")
    def test_assisted_widths(self):
        folder=a.ROOT/"local"
        image=a.CART.read_bytes()
        result=a.verify(folder,image,controls=a.CART.parent)
        self.assertTrue(result["assisted"])
        self.assertEqual(result["natural_frames"],8)
        self.assertEqual(result["gaps"],64)
        self.assertEqual(result["checkpoint"],28390)
        self.assertEqual(result["before"],"a10c9c90f4052cfac49d01bae7e346c9e323cb209a71f66304a883d452d9b47d")
        self.assertEqual(result,a.json.loads((folder/"results.json").read_text()))
        self.assertEqual(a.gallery(folder,result),(folder/"index.html").read_text())
        for text in a.CASES:
            self.assertEqual([v["gap"] for v in result["cases"][text]["rows"].values()],[5]*4)
        with self.assertRaises(ValueError):
            a.verify(folder,image,candidate="0"*64)
