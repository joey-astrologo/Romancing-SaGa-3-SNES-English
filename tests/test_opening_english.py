"""Cartridge, timing, live name and graphics checks for the first English speech."""
from contextlib import closing
from copy import deepcopy
import sqlite3
import struct
import unittest

from tools import cartridge, font, latin, opening, opening_english as first, opening_fit, regression as reg, relocation


class FirstLine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            _, cls.layout = opening.reassemble(db, cls.rom)
            cls.study = opening_fit.measure(db, cls.rom, cls.layout)
        cls.image, cls.page, cls.report = first.build(cls.rom, cls.layout, cls.study)

    def test_exact_patch_and_checksum(self):
        self.assertEqual(reg.sha(self.image), "e131f2c9d9ba8397af71466fd09f13695304e825345179446f13f299dfd5c7dd")
        self.assertEqual(self.report["changed_bytes"], 1657)
        self.assertEqual(self.report["stock_ranges"], 3072)
        self.assertEqual(struct.unpack_from("<HH", self.image, 0xFFDC), (0x6A13,0x95EC))
        self.assertEqual(sum(self.image)&65535, 0x95EC)
        restored = bytearray(self.image)
        for pos,n in ((0x1B86,4),(0xFFDC,4),(0x3A58E0,213),(0x3A59E0,14),(0x3A5A00,896),
                      (0x3CE030,34),(0x3CE060,494),(0x3F1FF7,5)):
            restored[pos:pos+n] = self.rom[pos:pos+n]
        self.assertEqual(restored, self.rom)
        with self.assertRaisesRegex(ValueError,"pristine"):
            first.build(self.image, self.layout, self.study)

    def test_only_first_speech_changes(self):
        self.assertEqual(self.image[0x3CE060:0x3CE0F7], self.rom[0x3C1399:0x3C1430])
        self.assertEqual(self.image[0x3CE12B:0x3CE24E], self.rom[0x3C1441:0x3C1564])
        self.assertEqual(self.image[0x3CE0F7:0x3CE12B], b"".join(self.page.tokens))
        self.assertEqual(self.image[0x3CE1F3:0x3CE1F5], b"\x4a\x02")
        self.assertEqual(self.image[0x3CE24B:0x3CE24E], b"\x32\x08\x48")
        self.assertEqual(self.report["widths"], [73,73])
        self.assertEqual(len(self.page.tokens), 15)
        self.assertEqual(self.page.tokens[5], b"\x24")
        self.assertEqual(self.page.tokens[-4:], (b"P",b"P",b"P",b","))

    def test_wrong_match_or_changed_wrapping_fails(self):
        for field,value in (("line",59200), ("offset","3C1431"), ("original_bytes",16),
                            ("pages",[["x","y"]]), ("pages",[["a"],["b"]])):
            bad = deepcopy(self.study)
            bad["windows"]["julian"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                first.compile_page(bad)

    def test_rom_glyphs_reproduce_both_rows(self):
        # Decode the actual mask and advance tables, independently of the builder.
        x = row = 0
        ink = [set(),set()]
        outline = [set(),set()]
        for pos,token in self.page.dispatches():
            if token[0] == 0x24:
                row, x = 1, 0
                continue
            if token[0] == 0x2C:
                break
            cursor = x-(self.image[pos]-0x50)
            for code in self.image[pos+1:pos+len(token)]:
                i = code-128
                self.assertIn(i, range(14))
                for y in range(16):
                    mask, bits = struct.unpack_from("<HH", self.image, cartridge.LETTERS+64*i+4*y)
                    for dx in range(16):
                        if x <= cursor+dx < x+16:
                            if mask & (0x8000>>dx):
                                outline[row].add((cursor+dx,y))
                            if bits & (0x8000>>dx):
                                ink[row].add((cursor+dx,y))
                cursor += self.image[cartridge.WIDTHS+i]
            x += 16
        for i,line in enumerate(self.page.lines):
            self.assertEqual(ink[i], latin.compose(line,latin.OPENING)[0])
            self.assertEqual(outline[i], {(x+dx,y+dy) for x,y in ink[i]
                                         for dx,dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1))})

    def test_background_tile_order_and_empty_blocks(self):
        raw = bytearray(struct.pack("<H",1291))
        for row, line in enumerate((*self.page.lines,"")):
            pixels = latin.compose(line,latin.OPENING)[0] if line else set()
            data = font.tiles(pixels,9)
            for i in range(36):
                y,x = divmod(i,18)
                index = (5 if row else 0)+x//2
                tile = 0x2400 + font.block_tile(index) + x%2 + 16*y
                raw.extend(struct.pack("<H",tile)+data[i*16:i*16+16])
        self.assertEqual(first.verify_tiles(raw,self.page),1291)
        for pos in (2,3,4,2+36*18,2+50*18,-1):
            bad = bytearray(raw)
            bad[pos] ^= 1
            with self.assertRaises(ValueError):
                first.verify_tiles(bad,self.page)
        with self.assertRaises(ValueError):
            first.verify_tiles(raw[:-1],self.page)

    def test_block_markers_and_rom_reads(self):
        rows = list(first.block_reads(self.page))
        self.assertEqual(len(rows),13)
        self.assertEqual(rows[0], [0xE0F8,0x50,0,0x309,0,0x2A2C,0xFA59E2,0xFA59E3,
                                   0xFA59EA,0xFA59EB,0xFA59EA,0xFA59EB])
        self.assertEqual(rows[-1],[0xE12A,0x50,0,0x309,0x107,0x2A7A])
        self.assertEqual([len(r) for r in rows[-3:]], [6,6,6])

    def test_cursor_translation_keeps_timing_names_and_handoff(self):
        rows = [(1,"selector","846"),(1,"event","846 FC E060 E24E"),(2,"step","FCE0F7 50"),
                (2,"fetch","E0F7"),(16,"step","FCE12A 2C"),(19,"step","FCE12B 2A"),
                (20,"fetch","FCE1F3"),(21,"step","7ED56D 8C"),(22,"fetch","FCE1F5"),
                (23,"step","FCE24C 848"),(23,"selector","848"),(23,"event","848 FC 1836 1867")]
        jp = [(1,"event","846 FC 1399 1564"),(2,"step","FC1430 22"),(2,"fetch","1430"),
              (16,"step","FC1440 2C"),(19,"step","FC1441 2A"),(20,"fetch","FC1509"),
              (21,"step","7ED56D 8C"),(22,"fetch","FC150B"),(23,"step","FC1562 848"),
              (23,"event","848 FC 1836 1867")]
        self.assertEqual(first.original_trace(rows,self.page,self.rom),jp)
        for i, value in ((1,"846 FC E060 E22B"),(2,"FCE0F7 51"),(3,"E0F8"),
                         (4,"FCE12A 24"),(5,"FC1441 2A"),(6,"FCE1D0"),
                         (7,"7ED56E 8C"),(9,"FCE24C 847")):
            bad = rows.copy()
            bad[i] = (*bad[i][:2],value)
            with self.subTest(i=i), self.assertRaises(ValueError):
                relocation.compare_rows(jp,first.original_trace(bad,self.page,self.rom))
        rows[4] = (13,"step","FCE12A 2C")
        with self.assertRaisesRegex(ValueError, "changed trace row"):
            relocation.compare_rows(jp,first.original_trace(rows,self.page,self.rom))
