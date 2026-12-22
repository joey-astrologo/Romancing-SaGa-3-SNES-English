"""Lookup table, exhaustive probe checks and pilot isolation."""
from contextlib import closing
import sqlite3
import unittest
from unittest.mock import patch

from tools import combined, regression as r, savegame, selector, selector_probe, sfc


ROWS = [(0x401,0x3A5840,0x3A58D7), (0x846,0x3CE060,0x3CE3F1)]


class EventDirectory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom, layout, room = r.verify_db(r.rom_bytes())
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.args = rom, layout, r.opening_fit.measure(db,rom,layout), room, r.font.english(db)
        cls.image, cls.records, cls.pages, cls.info = combined.build(*cls.args,directory=True)

    def test_sorted_rows_and_exclusive_end(self):
        table = bytes.fromhex("01 04 40 58 FA D7 58 46 08 60 E0 FC F1 E3")
        self.assertEqual(selector.encode(ROWS[::-1]),table)
        self.assertEqual(self.image[0x3A5E20:0x3A5E2E],table)
        self.assertEqual(self.info["directory"],dict(address="FA5E20",size=14,entries=2,
                                                     lookups=3072,unchanged=3070))

    def test_bounds_and_duplicate_ids(self):
        for rows in ([], ROWS*2, [(-1,1,2)], [(3072,1,2)], [(0,-1,1)], [(0,1,1)],
                     [(0,9,3)], [(0,65535,65536)], [(0,0x400000,0x400010)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                selector.encode(rows)
        for count,pos in ((0,0),(3073,0),(1,-1),(1,0x400000),(2,0x2DFFF3)):
            with self.assertRaises(ValueError):
                selector.assemble(count,pos)
        self.assertEqual(len(selector.encode([(n,0x2000+n,0x2001+n) for n in range(3072)])),21504)

    def test_assembly_and_pilot_isolation(self):
        base, records, pages, report = combined.build(*self.args)
        self.assertEqual((records,pages,report["events"]),(self.records,self.pages,self.info["events"]))
        self.assertEqual(r.sha(base),"af71864dd09aa08542766a5a1f0ca553717c99242dcdf1b2367cd3a25dac164e")
        self.assertEqual(r.sha(self.image),"cc4c7194048812a4461fb8e40ea1240e07e0f4ee14c7a158cbe5380ce40bceb1")
        self.assertEqual(self.image[0x1B86:0x1B8A],bytes.fromhex("22 E0 58 FA"))
        self.assertEqual(self.image[0x3A5800:0x3A5840],b"\xff"*64)
        self.assertEqual(self.info["selector_bytes"],84)
        self.assertEqual(self.info["checksum"],"CC24")
        restored = bytearray(self.image)
        for pos,size in ((0x1B86,4),(0xFFDC,4),(0x3A5800,59),(0x3A58E0,84),(0x3A5E20,14)):
            restored[pos:pos+size] = base[pos:pos+size]
        self.assertEqual(restored,base)

    def test_overlap_and_bank_limits(self):
        with patch.object(selector,"TABLE",0x3A5FF2):
            image,_,_,_ = combined.build(*self.args,directory=True)
            self.assertEqual(image[0x3A5FF2:0x3A6000],selector.encode(ROWS))
        for attr,pos in (("CODE",0x3A58D6),("TABLE",0x3A5A80),("TABLE",0x3A5FF3)):
            with patch.object(selector,attr,pos), self.assertRaisesRegex(ValueError,"overlaps|padding"):
                combined.build(*self.args,directory=True)

    def test_corrupt_row_rejected(self):
        for offset in range(14):
            image = bytearray(self.image)
            image[0x3A5E20+offset] ^= 1
            with self.assertRaises(ValueError):
                selector.verify(self.args[0],image,ROWS)

    def test_fixture_preserves_dispatch_and_selector(self):
        probe = selector_probe.fixture(self.image)
        self.assertEqual(len(probe),len(self.image))
        for a,b in ((0x1B4C,0x1B8E),(0x3A0000,0x3D0000)):
            self.assertEqual(probe[a:b],self.image[a:b])

    def test_sweep_rejects_missing_duplicate_wrong_and_slow_results(self):
        rom = self.args[0]
        targets = {n:(a,b) for n,a,b in ROWS}
        lines = []
        for n,_,a,b in sfc.event_ranges(rom):
            a,b = targets.get(n,(a,b))
            lines.append(f"{n:03X} {0xC0+(a>>16):02X} {a&65535:04X} {b&65535:04X} 1")
        def verify(rows):
            return selector_probe.verify(rom,ROWS,"\n".join(rows))
        self.assertEqual(verify(lines)["unchanged"],3070)
        with self.assertRaises(ValueError):
            verify(lines[:-1])
        for n,row in ((0,lines[1]),(0x401,"401 FA 5840 58D6 2"),(0x846,"846 FB E060 E3F1 1"),
                      (0xBFF,lines[-1][:-1]+"3"),(0,lines[0][:-1]+"0")):
            with self.assertRaisesRegex(ValueError,f"{n:03X}"):
                verify(lines[:n]+[row]+lines[n+1:])

    def test_save_matrix(self):
        extra = set(savegame.combined_loads("directory","combined"))
        self.assertEqual(len(extra),27)
        for core in r.LIBRETRO:
            for lang in ("combined","japanese","directory"):
                self.assertIn((core,core,lang,"directory"),extra)
                self.assertIn((core,core,"directory",lang),extra)
            for writer in r.LIBRETRO:
                self.assertIn((core,writer,"directory","japanese"),extra)
                self.assertIn((core,writer,"japanese","directory"),extra)
