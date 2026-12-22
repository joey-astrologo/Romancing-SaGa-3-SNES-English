"""Cartridge and replay invariants for the opening's live name."""
from contextlib import closing
from copy import deepcopy
import sqlite3
import unittest
from unittest.mock import patch

from tools import cartridge, latin, name_window as names, opening, opening_fit, regression, storm


class NameWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = regression.rom_bytes()
        with closing(sqlite3.connect((regression.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            _, cls.layout = opening.reassemble(db,cls.rom)
            cls.study = opening_fit.measure(db,cls.rom,cls.layout)
        cls.image, cls.pages, cls.report = names.build(cls.rom,cls.layout,cls.study)

    def test_audited_image(self):
        self.assertEqual(regression.sha(self.image),"8c4e806f55653031548a845ce38243c81cddd941d66fd37061ee969850793a6c")
        self.assertEqual(self.report["stock_ranges"],3072)
        self.assertEqual(self.report["changed_bytes"],3007)
        self.assertEqual(self.report["checksum"],"7367")
        restored = bytearray(self.image)
        for pos,size in ((0x1B86,4),(0xFFDC,4),(0x3A5880,329),(0x3A59E0,28),(0x3A5A00,128),
                         (0x3CE030,34),(0x3CE060,711),(0x3CE400,1792),(0x3F1FF7,5)):
            restored[pos:pos+size] = self.rom[pos:pos+size]
        self.assertEqual(restored,self.rom)

    def test_one_live_lookup_and_original_tail(self):
        previous,_,_ = storm.build(self.rom,self.layout,self.study)
        self.assertEqual(self.image[0x3CE060:0x3CE268],previous[0x3CE060:0x3CE268])
        self.assertEqual(self.image[0x3CE2D6:0x3CE327],self.rom[0x3C1513:opening.END])
        data = self.image[0x3CE268:0x3CE2D6]
        self.assertEqual(data.count(b"\x4A\x02"),1)
        self.assertEqual(data.count(b"\x2C"),2)
        self.assertEqual(self.image[0x3CE2AD:0x3CE2BA],bytes.fromhex("2C 2A 3C 00 10 23 4F 30 0A 05 4A 02 24"))
        self.assertEqual([p.start for p in self.pages[3:]],[0x3CE268,0x3CE2B7])
        self.assertEqual(self.image[0x3D1490:0x3D1498],bytes.fromhex("8C A8 50 50 50 50 50 50"))

    def test_decode_default_mask_planes(self):
        ink = latin.compose("Sarah",latin.OPENING)[0]
        outline = {(x+dx,y+dy) for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}
        for plane,expected in enumerate((ink|outline,ink)):
            raw = self.image[0x3A5A00+plane:0x3A5A80:2]
            actual = {(x,y) for x in range(32) for y in range(16) if raw[x//8*16+y] & (128 >> (x%8))}
            self.assertEqual(actual,expected)

    def test_reject_bad_layout_and_overlaps(self):
        for pages in ([["A"]],[*self.study["windows"]["name_token"]["shared"][:1],["Sarah","cute as a puppy!"]]):
            bad = deepcopy(self.study)
            bad["windows"]["name_token"]["shared"] = pages
            with self.assertRaisesRegex(ValueError,"layout"):
                names.build(self.rom,self.layout,bad)
        with patch.object(cartridge,"LETTERS",0x3A5F81), self.assertRaisesRegex(ValueError,"outside"):
            names.build(self.rom,self.layout,self.study)
        with self.assertRaisesRegex(ValueError,"span"):
            cartridge.assemble((1,10),(11,20),(19,21,22))

    def test_live_player_buffer_and_wrong_parent(self):
        lines = ["2019 player 02","2019 02 FCE2B9 E327 7ED56D D575 8CA88283848586AD"]
        names.verify_buffer(lines,4,2019,True)
        for bad in (["2019 table 02",lines[1]], lines+["2020 D56E FA5A00"],
                    [lines[0],lines[1].replace("E2B9","E2BA")],[lines[0],lines[1].replace("D575","D56F")],
                    [lines[0],lines[1][:-2]]):
            with self.assertRaises(ValueError):
                names.verify_buffer(bad,4,2019,True)

    def test_default_from_table_or_player(self):
        reads = [f"{10+block} {cursor} {base+i:06X}"
                 for block,(cursor,base) in enumerate((("D56E",0xFA5A00),("D56F",0xFA5A40))) for i in range(64)]
        for route,source in ((0,"table 00"),(4,"player 02")):
            lines = ["9 "+source,"9 02 FCE2B9 E327 7ED56D D56F 8CA8",*reads]
            names.verify_buffer(lines,route,9,False)
            with self.assertRaises(ValueError):
                names.verify_buffer(lines[:-1],route,9,False)

    def test_paired_name_dispatches_and_confirmation(self):
        expansion = [(1628,"step","FCE268 4A"),(1629,"step","7ED56D 8C"),(1630,"step","7ED56E A8")]
        before = [*expansion,(1632,"step","FCE26A 64"),(1652,"step","FCE272 2A"),(1732,"event","848 FC 1836 1867")]
        after = list(names.expected_pages("tavern-julian",self.pages,1628,1650,expansion))
        after.extend([(1712,"step","FCE2D6 2A"),(1792,"event","848 FC 1836 1867")])
        def compare(trace):
            return names.compare_traces("tavern-julian",self.pages,before,trace)
        self.assertEqual(compare(after)["pauses"],[1644,1670])
        for row in ((1650,"confirm","A"),(1661,"step","7ED56E A8"),(1663,"step","FCE2B9 24"),
                    (1710,"confirm","A"),(1712,"step","FCE2D6 2A")):
            i = after.index(row)
            for bad in (after[:i]+after[i+1:],after[:i]+after[i-1:]):
                with self.assertRaises(ValueError):
                    compare(bad)

    def test_tavern_boundaries_and_neighbors(self):
        for route,extra in (("tavern-sarah",59),("tavern-ellen",60)):
            self.assertEqual(names.later_row(route,(100,"event","849 FC"))[0],100+extra)
            self.assertEqual(names.later_row(route,(100,"selector","84A"))[0],159)
            self.assertEqual(names.later_row(route,(100,"read","FC19A7 4A")),(160,"read","FC19A7 4A"))
        for route in ("mikhail","tavern-khalid"):
            with self.assertRaises(ValueError):
                names.compare_traces(route,self.pages,[],[(500,"confirm","A")])
