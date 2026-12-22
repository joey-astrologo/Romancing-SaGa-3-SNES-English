"""Upper dialogue, simultaneous windows and stock dispatch timing in event 846."""
from contextlib import closing
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import sqlite3
import tempfile
import unittest

from tools import cartridge, name_window, opening, opening_english as first, opening_fit, regression, upper


class UpperWindows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = regression.rom_bytes()
        with closing(sqlite3.connect((regression.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            _, cls.layout = opening.reassemble(db,cls.rom)
            cls.study = opening_fit.measure(db,cls.rom,cls.layout)
        cls.image, cls.pages, cls.report = upper.build(cls.rom,cls.layout,cls.study)

    def test_exact_image_and_unchanged_gaps(self):
        self.assertEqual(regression.sha(self.image),"ed4cad1fd0d0fc6c97299afb586d506a2a89a1b6acc6d4f357172d5c41766fb8")
        self.assertEqual(self.report["changed_bytes"],3347)
        self.assertEqual(self.report["stock_ranges"],3072)
        self.assertEqual(self.report["checksum"],"74A5")
        restored = bytearray(self.image)
        for pos,size in ((0x1B86,4),(0xFFDC,4),(0x3A5880,349),(0x3A59E0,31),(0x3A5A00,128),
                         (0x3CE030,34),(0x3CE060,838),(0x3CE400,1984),(0x3F1FF7,5)):
            restored[pos:pos+size] = self.rom[pos:pos+size]
        self.assertEqual(restored,self.rom)

    def test_only_replace_two_speeches(self):
        baseline,_,_ = name_window.build(self.rom,self.layout,self.study)
        self.assertEqual(self.image[0x3CE060:0x3CE206],baseline[0x3CE060:0x3CE206])
        self.assertEqual(self.image[0x3CE25C:0x3CE276],baseline[0x3CE21F:0x3CE239])
        self.assertEqual(self.image[0x3CE2D7:0x3CE3A6],baseline[0x3CE258:0x3CE327])
        self.assertEqual(self.image[0x3CE336:0x3CE339],bytes.fromhex("4A 02 24"))
        self.assertEqual(self.image[0x3CE3A3:0x3CE3A6],bytes.fromhex("32 08 48"))
        self.assertEqual(self.image[0x3CE400:0x3CEB00],baseline[0x3CE400:0x3CEB00])

    def test_sarah_wraps_without_double_newline(self):
        page = self.pages[3]
        self.assertEqual(page.tokens[17:],(b"\x24",)+(b"\x50",)*4+(b"\x2C",))
        self.assertEqual(page.tokens.count(b"\x24"),1)
        reads = list(first.block_reads(page,0x2884,64))
        self.assertEqual(len(reads),21)
        self.assertEqual([r[4:6] for r in (reads[8],reads[9],reads[17])],
                         [[8,0x2894],[256,0x28C4],[512,0x2904]])
        self.assertTrue(all(r[2]==64 for r in reads))

    def test_thomas_uses_three_rows_and_preserves_start_of_name(self):
        page = self.pages[4]
        reads = list(first.block_reads(page,0x288C,64))
        self.assertEqual(len(reads),24)
        self.assertEqual([r[5] for r in reads[::8]],[0x288C,0x28CC,0x290C])
        self.assertEqual([i for i,row in enumerate(reads) if len(row)==6],[6,7,14,15,23])
        self.assertEqual(self.pages[-2].start,0x3CE2E7)
        self.assertEqual(self.pages[-1].start,0x3CE336)

    def test_reject_layout_or_span_drift(self):
        for key in upper.SPEAKERS:
            changed = deepcopy(self.study)
            changed["windows"][key]["pages"][0].pop()
            with self.assertRaisesRegex(ValueError,"upper layout"):
                upper.build(self.rom,self.layout,changed)
        with self.assertRaisesRegex(ValueError,"upper spans"):
            cartridge.assemble((1,5),(7,10),(31,35,40),((11,20),(20,30)))

    def test_exact_dispatch_mapping_and_wrong_pause(self):
        mapping = upper.dispatch_map(self.pages,self.rom)
        self.assertEqual(len(mapping),50)
        self.assertEqual(mapping[0xE21E],(0x2C,0xE25B,0x2C))
        self.assertEqual(mapping[0xE257],(0x2C,0xE2D6,0x2C))
        for page in self.pages[3:5]:
            broken = replace(page,tokens=page.tokens[:-2]+(b"\x2C",))
            pages = [broken if p==page else p for p in self.pages]
            with self.assertRaisesRegex(ValueError,"pause"):
                upper.dispatch_map(pages,self.rom)

    def test_fetches_and_nested_name_keep_frames(self):
        before = [(900,"event","846 FC E060 E327"),(1589,"step","FCE21E 2C"),
                  (1589,"fetch","E21E"),(1622,"step","FCE21F 2A"),(1682,"step","FCE258 48"),
                  (1749,"fetch","FCE2B7"),(1750,"step","7ED56D 8C"),(1751,"fetch","D56E"),
                  (1753,"fetch","FCE2B9"),(1942,"step","FCE325 848")]
        expected = ["846 FC E060 E3A6","FCE25B 2C","E25B","FCE25C 2A","FCE2D7 48",
                    "FCE336","7ED56D 8C","D56E","FCE338","FCE3A4 848"]
        result = list(upper.expected_trace(before,upper.dispatch_map(self.pages,self.rom)))
        self.assertEqual(result,[(f,k,v) for (f,k,_),v in zip(before,expected)])
        with self.assertRaises(ValueError):
            upper.compare_traces("julian",self.pages,before,result,self.rom)
        with self.assertRaises(ValueError):
            upper.compare_traces("mikhail",self.pages,before,result,self.rom)

    def test_reject_stale_capture_and_one_bit_tile_damage(self):
        with tempfile.TemporaryDirectory() as tmp:
            shots = Path(tmp)
            (shots/"thomas.bin").write_bytes(b"00"+bytes(1944))
            for key,frame in (("lead",b"11"),("name",b"22")):
                (shots/f"{key}.bin").write_bytes(frame+bytes(1944))
                (shots/f"{key}-upper.bin").write_bytes(frame+bytes(1944))
            upper.verify_retained(shots)
            for bad in (b"11"+bytes(1944),b"22"+bytes(1943)+b"\x01"):
                (shots/"name-upper.bin").write_bytes(bad)
                with self.assertRaisesRegex(ValueError,"Thomas"):
                    upper.verify_retained(shots)
