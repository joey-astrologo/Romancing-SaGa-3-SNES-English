"""Independent checks for the room font and rendering regression."""
from contextlib import closing
import json
import sqlite3
import struct
import unittest

from tools import font, latin, regression as reg


class FontChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            cls.lines = font.english(db)

    def test_source_layout_and_two_byte_codes(self):
        self.assertEqual(font.source(0x5B), 0x2C0130)
        self.assertEqual(font.source(0x2114), 0x2C2240)
        for code in (0x4F,0x100,0x1FFF,0x2400):
            with self.assertRaises(ValueError):
                font.source(code)
        trace, rows = font.japanese(self.rom)
        self.assertEqual(len(trace),25)
        self.assertEqual(sum(len(t)-6 for t in trace),750)
        self.assertEqual(trace[0][6:10],[0xEC0130,0xEC0138,0xEC0131,0xEC0139])
        self.assertEqual(trace[0][-2:],[0xEC01B6,0xEC01BE])
        self.assertEqual(trace[12][:2], [0x8E2,0x2114])
        self.assertEqual([(i,len(data)//64) for i,data in rows],[(0,3),(3,8),(11,7),(18,6)])
        self.assertEqual([t[4] for t in trace[10:13]], [0x2990,0x2990,0x29C2])
        self.assertEqual([t[5] for t in trace[3:12]], [0,14,12,10,8,6,4,2,0])

    def test_outline_and_two_bit_planes(self):
        data=font.tiles({(7,7)},1)
        self.assertEqual(len(data),64)
        self.assertEqual(data[1],0xAA)
        self.assertEqual(data[14] & 3,3)
        self.assertEqual(data[15] & 3,1)
        self.assertEqual(data[30] & 128,128)
        self.assertEqual(data[31] & 128,0)
        self.assertEqual(data[32] & 1,1)
        for x,y in ((0,4),(4,0),(15,10),(11,15)):
            with self.assertRaisesRegex(ValueError,"Clipped"):
                font.tiles({(x,y)},1)
        with self.assertRaises(ValueError):
            font.tiles({(1,1)},10)

    def test_widths_and_budget(self):
        self.assertEqual([w for _,w,_ in self.lines],[119,113,117])
        self.assertEqual([len(text) for text,_,_ in self.lines],[21,21,22])
        self.assertEqual([len(b) for _,_,b in self.lines],[512]*3)
        self.assertEqual([font.block_tile(i) for i in (0,7,8,16,23)],
                         [0x80,0x8E,0xA0,0xC0,0xCE])
        self.assertLess(latin.compose("iii")[1],latin.compose("WWW")[1])
        for text in ("", "  ", "漢", "*pause"):
            with self.assertRaises(ValueError):
                latin.compose(text)

    def test_changed_source_and_overflow(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE messages(line INTEGER, en_cells TEXT)")
            for cells, reason in ((["W"*15,"*pause","*newline"],"overflow"),
                                  (["Wait","*newline"], "controls")):
                db.execute("INSERT INTO messages VALUES(62400,?)",(json.dumps(cells),))
                with self.assertRaisesRegex(ValueError,reason):
                    font.english(db)
                db.rollback()
            with self.assertRaisesRegex(ValueError,"Missing"):
                font.english(db)

    def test_tilemap_palette_list_and_position_are_checked(self):
        # Assemble a small independent snapshot of three full blocks of 32 tiles.
        data=bytearray(2500)
        lines=[]
        for row,(_,_,pattern) in enumerate(self.lines):
            lines.append((row*8,pattern))
            data[384+row*512:384+(row+1)*512]=pattern
            first=[0x2480,0x2CA0,0x24C0][row]
            for half in (0,1):
                struct.pack_into("<16H",data,row*128+4+64*half,*range(first+16*half,first+16*half+16))
            if row:
                struct.pack_into("<9H",data,2432+32*(row-1),8,*range(first,first+16,2))
        struct.pack_into("<HH",data,2496,0x2982,0x29C2)
        font.verify_snapshot(data,lines,0)
        for pos in (4,133,384,1919,2432,2466,2498):
            broken=data.copy()
            broken[pos]^=1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                font.verify_snapshot(broken,lines,0)
        with self.assertRaises(ValueError):
            font.verify_snapshot(data,lines,1)
        with self.assertRaises(ValueError):
            font.verify_snapshot(data[:-1],lines,0)
