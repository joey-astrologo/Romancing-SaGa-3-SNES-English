"""Indexed lookup, natural input schedules, observed ROM accesses and preview guards."""
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from tools import batch, compatibility as c, core_boot, latin, multibank as mb


class Compatibility(unittest.TestCase):
    def test_index_ranges(self):
        rows = [(n,0,1) for n in (0x849,0x84A,0x84C,0x00E,0x846)]
        index = mb.index_rows(rows)
        self.assertEqual(len(index),384)
        self.assertEqual(index[0x848//8],2)
        self.assertEqual(index[-1],4)
        reads = list(c.directory_reads(rows,[0x84A]))
        self.assertEqual(reads[:2],[mb.INDEX+265,mb.INDEX+266])
        self.assertEqual([a-mb.TABLE for a in reads[2:]],[14,15,21,22,23,24,26,27,25])
        for bad in ([],rows+rows,[(n,0,1) for n in range(257)],[(3072,0,1)]):
            with self.assertRaises(ValueError):
                mb.index_rows(bad)

    def test_natural_schedules(self):
        self.assertEqual(len(list(c.core_cases())),39)
        self.assertEqual({v[0] for v in c.ROUTES.values()},set(range(8)))
        self.assertEqual(len({line for shots in core_boot.NATURAL.values() for line in shots.values()}),19)
        for frame in range(10523):
            self.assertEqual(core_boot.button(frame,"field-katarina"),core_boot.button(frame,"wait"))
        self.assertEqual(core_boot.button(375,"field-khalid"),core_boot.DOWN)
        self.assertIsNone(core_boot.button(375,"field-julian"))

    def test_snes9x_capture_offset_only_applies_to_julian(self):
        for route,shots in core_boot.NATURAL.items():
            for core in ("bsnes","bsnes2014_accuracy","snes9x"):
                expected = 30 if (route,core)==("field-julian","snes9x") else 0
                self.assertEqual(core_boot.natural_shots(route,core),
                                 {t+expected:line for t,line in shots.items()})

    def test_reads_are_limited_to_the_current_script(self):
        build = None,b"",dict(dispatch=116),{},[(0x84C,0x216000,0x216111)],set()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder/"storage.tsv"
            valid = "1 exec EDFE00 E16002 6111 0 1\n1 read E16003 E16002 6111 0 0\n"
            path.write_text(valid)
            self.assertEqual(c.storage(folder,build,[]),dict(instructions=1,script=1))
            for row in ("1 read E16003 E16002 6112 0 0","1 read E16003 E16002 6111 1 0",
                        "1 read E16111 E16110 6111 0 0","1 exec E16002 E16002 6111 0 1",
                        "1 read EDF002 E16002 6111 0 1","1 read ED6003 E16002 6111 0 0"):
                path.write_text(valid+row+"\n")
                with self.assertRaises(ValueError):
                    c.storage(folder,build,[])

    def test_relocated_state_only_changes_known_addresses(self):
        old = {"6500":dict(event="84C",pc="FC1C8F",end="23E7",hero=0)}
        new = {"6500":dict(event="84C",pc="E16028",end="69A2",hero=0)}
        args = dict(events={"84C":dict(end="E169A2")}),{"84C":{0xFC1C8F:0xE16028}}
        c.compare_state(old,new,*args)
        for k,value in (("hero",1),("pc","E16029"),("end","69A1")):
            with self.assertRaises(ValueError):
                c.compare_state(old,{"6500":{**new["6500"],k:value}},*args)

    def test_ink_must_be_complete_and_unique(self):
        item = dict(line=1,rows=[dict(text="Wait")],width=9,height=3)
        ink = latin.compose("Wait",batch.FONT)[0]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.png"
            board = Image.new("RGB",(256,224))
            for y in (32,96):
                for a,b in ink:
                    board.putpixel((16+a,y+b),(255,255,255))
                board.save(path)
                if y==32:
                    self.assertEqual(c.find_ink(path,"snes9x",item),(16,32,len(ink)))
                else:
                    with self.assertRaises(ValueError):
                        c.find_ink(path,"snes9x",item)

    def test_no_preview_from_unrelated_run(self):
        with self.assertRaisesRegex(ValueError,"Missing dialogue"):
            c.preview((None,b"wrong",{}),dict(passed=True,image="wrong"))
