"""Two English speech windows, with Ellen's extra confirmation on real game controls."""
from contextlib import closing
from copy import deepcopy
import sqlite3
import struct
import unittest
from unittest.mock import patch

from tools import cartridge, font, latin, opening, opening_fit, regression as reg, storm


class Storm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            _, cls.layout = opening.reassemble(db, cls.rom)
            cls.study = opening_fit.measure(db, cls.rom, cls.layout)
        cls.image, cls.pages, cls.report = storm.build(cls.rom,cls.layout,cls.study)

    def test_exact_image(self):
        self.assertEqual(reg.sha(self.image),"87133b54988f064b96732c37e45398e54c2d44c74833e97312743fb5c9169cd4")
        self.assertEqual(self.report["changed_bytes"],2554)
        self.assertEqual(self.report["stock_ranges"],3072)
        self.assertEqual(struct.unpack_from("<HH",self.image,0xFFDC),(0x5D5A,0xA2A5))
        restored = bytearray(self.image)
        for pos,size in ((0x1B86,4),(0xFFDC,4),(0x3A58E0,223),(0x3A59E0,26),(0x3CE030,34),
                         (0x3CE060,611),(0x3CE400,1664),(0x3F1FF7,5)):
            restored[pos:pos+size] = self.rom[pos:pos+size]
        self.assertEqual(restored,self.rom)

    def test_page_transition_and_untouched_japanese(self):
        self.assertEqual(self.image[0x3CE060:0x3CE0F7],self.rom[opening.START:0x3C1430])
        self.assertEqual(self.image[0x3CE12B:0x3CE16E],self.rom[0x3C1441:0x3C1484])
        self.assertEqual(self.image[0x3CE1FB:0x3CE2C3],self.rom[0x3C149C:opening.END])
        self.assertEqual(self.image[0x3CE198:0x3CE1A2],bytes.fromhex("2C 2A 3C 00 10 23 4F 30 0A 05"))
        self.assertEqual(self.image[0x3CE1FA:0x3CE1FD],bytes.fromhex("2C 4B 04"))
        self.assertEqual(self.image[0x3CE268:0x3CE26A],bytes.fromhex("4A 02"))
        self.assertEqual(self.image[0x3CE2C0:0x3CE2C3],bytes.fromhex("32 08 48"))
        for page, start, size in zip(self.pages,(0x3CE0F7,0x3CE16E,0x3CE1A2),(52,43,89)):
            self.assertEqual(page.start,start)
            self.assertEqual(self.image[start:start+size],b"".join(page.tokens))
            self.assertEqual(page.tokens.count(b"\x2C"),1)
            self.assertEqual(page.tokens[-1],b"\x2C")

    def test_all_english_rows_from_cartridge_masks(self):
        used = set()
        for page in self.pages:
            rows = [set() for _ in page.lines]
            row = col = 0
            for pos,token in page.dispatches():
                if token == b"\x24":
                    row += 1
                    col = 0
                    continue
                if token == b"\x2C":
                    break
                x = col*16 - (self.image[pos]-0x50)
                for code in self.image[pos+1:pos+len(token)]:
                    index = code-128
                    used.add(index)
                    for y in range(16):
                        bits, = struct.unpack_from("<H",self.image,0x3CE402+index*64+y*4)
                        for j in range(16):
                            if (x+j)//16 == col and bits & (0x8000>>j):
                                rows[row].add((x+j,y))
                    x += self.image[0x3A59E0+index]
                col += 1
            self.assertEqual(rows,[latin.compose(line,latin.OPENING)[0] for line in page.lines])
        self.assertEqual(used,set(range(26)))

    def test_reject_overlap_bad_window_or_unexpected_pages(self):
        with patch.object(cartridge,"STORM_LETTERS",0x3CE1A0), self.assertRaisesRegex(ValueError,"overlap"):
            storm.build(self.rom,self.layout,self.study)
        for field,value in (("line",59172),("pages",[["a"]]),("original_bytes",23)):
            changed = deepcopy(self.study)
            changed["windows"]["ellen"][field] = value
            with self.assertRaisesRegex(ValueError,"layout"):
                storm.build(self.rom,self.layout,changed)
        bad = bytearray(self.rom)
        bad[0x3C1483] ^= 1
        with self.assertRaisesRegex(ValueError,"tail"):
            storm.build(bad,self.layout,self.study)

    def test_reuse_window_map_and_all_three_rows(self):
        a,b = [list(storm.first.block_reads(p,0x2A22)) for p in self.pages[1:]]
        self.assertEqual((len(a),len(b)),(9,19))
        self.assertEqual([a[0][5],a[-1][5]],[0x2A22,0x2A32])
        self.assertEqual([b[i][5] for i in (0,7,13,18)],[0x2A22,0x2A62,0x2AA2,0x2AAC])
        self.assertEqual([b[i][4] for i in (0,7,13,18)],[0,256,512,517])
        self.assertEqual([len(font.tiles(latin.compose(t,latin.OPENING)[0],n))
                          for t,n in zip(self.pages[2].lines,(7,6,6))],[448,384,384])

    def test_one_press_per_page_and_delayed_input(self):
        for turn in (1500,1560):
            rows = list(storm.expected_pages(self.pages,1446,turn,True))
            self.assertEqual([f for f,k,v in rows if k=="confirm"],[turn,turn+60])
            self.assertEqual([f for f,k,v in rows if k=="step" and v.endswith(" 2C")],[1455,turn+30])
            self.assertIn((turn+2,"step","FCE199 2A"),rows)
            self.assertIn((turn+9,"step","FCE1A2 50"),rows)

    def test_reject_missing_or_duplicate_press_bad_marker_and_wrong_resume(self):
        before = [(1416,"step","FCE16E 22"),(1433,"step","FCE185 2C"),
                  (1442,"step","FCE186 4B"),(1672,"event","848 FC 1836 1867")]
        after = list(storm.expected_pages(self.pages,1416,1440,False))
        after.extend([(1502,"step","FCE1FB 4B"),(1732,"event","848 FC 1836 1867")])
        self.assertEqual(storm.compare_traces("fixed",self.pages,before,after)["handoff"],1732)
        for bad in (after[:10]+after[11:],after[:11]+after[10:],after[1:],
                    after[:-2]+[(1502,"step","FCE186 4B"),after[-1]],
                    after[:-1]+[(1731,"event","848 FC 1836 1867")]):
            with self.assertRaises(ValueError):
                storm.compare_traces("fixed",self.pages,before,bad)

    def test_neighbors_name_buffer_and_tavern_timing(self):
        for name in ("tavern-khalid","mikhail"):
            self.assertEqual(storm.delay(name),0)
            with self.assertRaises(ValueError):
                storm.compare_traces(name,self.pages,[],[(42,"confirm","A")])
        for name,delta in (("tavern-sarah",62),("tavern-thomas",59)):
            self.assertEqual(storm.later_row(name,(100,"selector","849")),(100+delta,"selector","849"))
            self.assertEqual(storm.later_row(name,(100,"step","7ED56D 8C")),(160,"step","7ED56D 8C"))
            self.assertEqual(storm.later_row(name,(100,"fetch","FCE1F3")),(160,"fetch","FCE268"))
