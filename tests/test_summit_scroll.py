"""Only the verified full-row scroll can defer the escort glyph's return."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import multibank_check as mc


class EscortScroll(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root/"windows.tsv"
        self.rows = ("9943 852 step ED65CA 55 00 40 01 040E 030D 0E\n"
                     "9943 852 glyph ED65CB 8A 00 40 01 040E 030D 0E\n"
                     "9945 852 return ED65CE 50 00 40 01 040E 0300 00\n")
        self.data = bytes(0x2D65CB)+bytes.fromhex("8a 82 80 50")
        self.markers = {0xED65CB}

    def test_requires_explicit_case(self):
        self.log.write_text(self.rows)
        with self.assertRaisesRegex(ValueError,"glyph return"):
            mc.observe(self.root,self.data,self.markers)
        steps,seen = mc.observe(self.root,self.data,self.markers,escort_scroll=True)
        self.assertEqual(seen,self.markers)
        self.assertEqual(steps[0][:3],(9943,0xED65CA,0x55))

    def test_reject_wrong_scroll(self):
        for data in ("",self.rows*2,self.rows.replace("9945","9944"),
                     self.rows.replace("030D","030C"),self.rows.replace("65CE","65CD"),
                     self.rows.replace("852","853")):
            self.log.write_text(data)
            with self.subTest(data=data),self.assertRaisesRegex(ValueError,"escort scroll"):
                mc.observe(self.root,self.data,self.markers,escort_scroll=True)
