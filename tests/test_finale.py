"""All seven English speeches in opening event 846."""
from contextlib import closing
from copy import deepcopy
from dataclasses import replace
import sqlite3
import unittest
from unittest.mock import patch

from tools import cartridge, finale, name_window, opening, opening_english as first, opening_fit, regression, upper


class CompleteOpening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = regression.rom_bytes()
        with closing(sqlite3.connect((regression.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            _, cls.layout = opening.reassemble(db,cls.rom)
            cls.study = opening_fit.measure(db,cls.rom,cls.layout)
        cls.image, cls.pages, cls.report = finale.build(cls.rom,cls.layout,cls.study)

    def test_audited_image(self):
        self.assertEqual(regression.sha(self.image),"3b4c845319d3011c3799b85666b12fca984315c11d3300b6d2761d7b3b6907bd")
        self.assertEqual(self.report["stock_ranges"],3072)
        self.assertEqual(self.report["changed_bytes"],3569)
        self.assertEqual(self.report["checksum"],"E3DD")
        self.assertEqual(self.report["lines"],list(opening.LINES))
        self.assertEqual(len(self.pages),9)
        restored = bytearray(self.image)
        for pos,size in ((0x1B86,4),(0xFFDC,4),(0x3A5880,369),(0x3A5A00,128),(0x3A5A80,33),
                         (0x3CE030,34),(0x3CE060,913),(0x3CE400,2112),(0x3F1FF7,5)):
            restored[pos:pos+size] = self.rom[pos:pos+size]
        self.assertEqual(restored,self.rom)

    def test_preserve_prior_speeches_and_final_controls(self):
        before,_,_ = upper.build(self.rom,self.layout,self.study)
        self.assertEqual(self.image[0x3CE060:0x3CE36F],before[0x3CE060:0x3CE36F])
        self.assertEqual(self.image[0x3CE35F:0x3CE36F],bytes.fromhex("3C 06 10 A3 4F 30 03 05 4F 30 07 05 4F 30 0C 01"))
        self.assertEqual(self.image[0x3CE393:0x3CE3A5],self.rom[0x3C1538:0x3C154A])
        self.assertEqual(self.image[0x3CE3EB:0x3CE3F1],bytes.fromhex("2A 4F 0D 32 08 48"))
        self.assertEqual(self.image[0x3CE3F1:0x3CE400],b"\xFF"*15)
        self.assertEqual(self.image[0x3A5A80:0x3A5A9F],before[0x3A59E0:0x3A59FF])
        self.assertEqual(self.image[0x3CE400:0x3CEBC0],before[0x3CE400:0x3CEBC0])

    def test_laughter_blank_row_and_inset(self):
        page = self.pages[-2]
        self.assertEqual(page.lines[0],"")
        self.assertEqual(len(page.lines[1])-len(page.lines[1].lstrip()),13)
        self.assertEqual(page.tokens[0],b"\x24")
        self.assertEqual(page.tokens[-4:],(b"\x50",)*3+(b"\x2C",))
        reads = list(first.block_reads(page,0x2A28,64))
        self.assertEqual(len(reads),9)
        self.assertEqual([row[4:6] for row in reads],[[256+i,0x2A68+2*i] for i in range(9)])

    def test_rain_uses_both_rows_and_last_glyph(self):
        page = self.pages[-1]
        self.assertEqual(page.tokens[8],b"\x24")
        self.assertEqual(page.tokens[-2:],(b"\x50",b"\x2C"))
        reads = list(first.block_reads(page,0x2A28))
        self.assertEqual(len(reads),15)
        self.assertEqual([reads[i][5] for i in (0,7,8,14)],[0x2A28,0x2A36,0x2A68,0x2A74])
        indices = {c-128 for page in self.pages for token in page.tokens if token[0]>=0x50 for c in token[1:]}
        self.assertEqual(indices,set(range(33)))

    def test_reject_bad_layout_and_moved_tail(self):
        for key in finale.KEYS:
            study = deepcopy(self.study)
            study["windows"][key]["pages"][0].pop()
            with self.assertRaisesRegex(ValueError,"layout"):
                finale.build(self.rom,self.layout,study)
        bad = bytearray(self.rom)
        bad[0x3C152B] ^= 1
        with self.assertRaisesRegex(ValueError,"tails"):
            finale.build(bad,self.layout,self.study)

    def test_reject_width_or_script_overlap(self):
        for address in (0x3A5A7F,0x3A5FDF):
            with patch.object(cartridge,"FINAL_WIDTHS",address), self.assertRaisesRegex(ValueError,"overlap"):
                finale.build(self.rom,self.layout,self.study)
        with patch.object(cartridge,"STORM_LETTERS",0x3CE3F0), self.assertRaisesRegex(ValueError,"overlap"):
            finale.build(self.rom,self.layout,self.study)
        with self.assertRaisesRegex(ValueError,"final spans"):
            cartridge.assemble((1,5),(7,10),(31,35,40),((11,20),(21,30)),((40,50),(51,60)))

    def test_speech_mapping_and_transfer(self):
        mapping = upper.map_speeches(self.pages[-2:],self.rom,finale.SOURCE,finale.SIZE,0x3CE36F-0x3C152D)
        self.assertEqual(len(mapping),28)
        before = [(900,"event","846 FC E060 E3A6"),(1750,"step","7ED56D 8C"),
                  (1826,"step","FCE379 2C"),(1862,"fetch","E37A"),(1887,"step","FCE39F 2C"),
                  (1942,"step","FCE3A3 32"),(1942,"step","FCE3A4 848")]
        values = ["846 FC E060 E3F1","7ED56D 8C","FCE392 2C","E393","FCE3EA 2C","FCE3EE 32","FCE3EF 848"]
        after = list(finale.expected_trace(before,mapping))
        self.assertEqual(after,[(f,k,v) for (f,k,_),v in zip(before,values)])
        with self.assertRaises(ValueError):
            finale.compare_traces("julian",self.pages,before,after,self.rom)
        bad = replace(self.pages[-1],tokens=self.pages[-1].tokens[:-2]+(b"\x2C",))
        with self.assertRaisesRegex(ValueError,"pause"):
            upper.map_speeches((self.pages[-2],bad),self.rom,finale.SOURCE,finale.SIZE,0x3CE36F-0x3C152D)

    def test_nested_name_keeps_cursor_but_returns_to_longer_script(self):
        lines = ["2019 player 02","2019 02 FCE338 E3F1 7ED56D D575 8CA88283848586AD"]
        name_window.verify_buffer(lines,4,2019,True,127,75)
        for bad in (lines[1].replace("E3F1","E3A6"),lines[1].replace("E338","E383")):
            with self.assertRaises(ValueError):
                name_window.verify_buffer([lines[0],bad],4,2019,True,127,75)
