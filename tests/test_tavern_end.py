"""The completed Sinon event and playable cartridge."""
from contextlib import closing
from pathlib import Path
import sqlite3
import struct
import tempfile
import unittest
from unittest.mock import patch

from tools import arrival, ending_check, latest, lettering, name_window
from tools import regression as r, ship, sinon, tavern, tavern_end as end


class Ending(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args,cls.old,cls.new,cls.previous,cls.scene = ending_check.cartridges()
        cls.rom = cls.args[0]
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            db.backup(cls.db)
        _,cls.layout = sinon.reassemble(cls.db,cls.rom)

    def test_latest_export(self):
        image,_,_,info = self.new
        self.assertEqual(r.sha(image),"8c19c71205e0f06b80fdfa044c84a2c91cf38f2db03f6c9392c748d7c43bba73")
        self.assertEqual(info["checksum"],"C9EE")
        self.assertEqual(info["events"]["84A"],dict(start="FCE400",end="FCE93D",size=1341))
        self.assertEqual(info["directory"]["unchanged"],3068)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            export = latest.export
            with patch.object(latest,"export",side_effect=lambda *a:export(*a,dest)), patch("builtins.print"):
                latest.build_latest()
            self.assertEqual((dest/latest.ROM).read_bytes(),image)
            ips = (dest/latest.PATCH).read_bytes()
            self.assertEqual(len(ips),8340)
            self.assertEqual(r.sha(ips),"a4d6c2d37b3ed9f59d2534f1e26a6ad91d7adf32f01dba7d8256f9de99b21b23")
            self.assertEqual(latest.apply(self.rom,ips),image)

    def test_lookup_table_and_placement(self):
        s,image = self.scene,self.new[0]
        self.assertEqual(self.new[3]["glyphs"],44)
        self.assertEqual(set(lettering.TAVERN_END)-set(lettering.SHIP),{"J"})
        self.assertEqual(image[arrival.TARGET:s.at(end.START)],self.old[0][arrival.TARGET:s.at(end.START)])
        self.assertEqual(image[sinon.START:sinon.END],self.rom[sinon.START:sinon.END])
        self.assertEqual(image[s.at(end.END):s.at(sinon.END)],self.rom[end.END:sinon.END])
        self.assertEqual(image[end.TABLE:0x2DCE80],s.table_and_masks)
        entries = list(struct.iter_unpack("<H4sH",image[end.TABLE:end.MASKS]))
        for (back,name,index),pc,slot,first in zip(entries,(ship.FROM,ship.TO,end.LOANNE,end.JULIAN),
                                                  (25,9,8,0),(3,7,18,22)):
            self.assertEqual((back,index),(s.at(pc+2)&65535,first))
            self.assertEqual(image[s.at(pc):s.at(pc+2)],bytes([0x3B if slot else 0x4A,slot]))
            off = 0x3D1DC0+10*slot if slot else 0x3D1480
            self.assertEqual(name,self.rom[off:off+4])
        self.assertEqual(s.table_and_masks[-512:],name_window.default_masks(s.closing[1],lettering.TAVERN_END,8)[-256:]
                         +name_window.default_masks("Julian,",lettering.TAVERN_END,4))

    def test_all_routes_keep_their_pauses_and_exit(self):
        s = self.scene
        self.assertEqual([s.at(i) for i in end.PAUSES],[0x3CE768,0x3CE7D5,0x3CE812,0x3CE89F,0x3CE937])
        for hero,(_,actor,_) in tavern.ROUTES.items():
            for custom in (False,True) if hero=="julian" else (False,):
                steps = list(sinon.expected_steps(self.rom,self.layout,actor,custom_julian=custom))
                trial = list(s.translate_steps(steps))
                self.assertEqual([i for i in steps if not i.startswith("FC")],
                                 [i for i in trial if not i.startswith("FC")])
                for step in trial:
                    if step.startswith("FC"):
                        addr,code = step.split()
                        self.assertEqual(self.new[0][int(addr,16)-0xC00000],int(code,16))
                if hero in ("thomas","sarah"):
                    self.assertFalse(s.closing_indices(hero,custom))
                    self.assertNotIn("capture 1AD3",trial)
                else:
                    self.assertEqual(trial[-1],"FCE93A 32")
                    self.assertEqual(len(s.closing_indices(hero,custom)),364 if custom else 363)
                    self.assertEqual([i for i in trial if i.startswith("capture")][-5:],
                                     [f"capture {i&65535:04X}" for i in end.PAUSES])

    def test_reject_stale_inputs(self):
        for line in (59872,59891):
            with self.assertRaises(ValueError), self.db:
                self.db.execute("UPDATE messages SET en_cells=replace(en_cells,'*pause','*newline') WHERE line=?",(line,))
                end.english(self.db)
        for pos in (end.TABLE,0x2DCE7F,0x3D1480,0x3D1E10,0x3CE93C):
            damaged = bytearray(self.rom)
            damaged[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                end.compile_event(damaged,self.previous,self.scene.closing,lettering.TAVERN_END)

    def test_reject_timing_and_lookup_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            before,after = [Path(tmp)/key for key in ("before","after")]
            for folder in (before,after):
                (folder/"sinon").mkdir(parents=True)
            def trace(scene,shift):
                def pc(pos):
                    return f"{scene.at(pos)+0xC00000:06X}"
                return (f"10 {pc(end.START)} 50 0000 040E\n"
                        f"{20+shift} {pc(end.LOANNE)} 3B 0000 040E\n"
                        f"{21+shift} 7ED56D AC 0000 040E\n"
                        f"41 {pc(end.CARGO)} 2C 0000 040E\n47 capture 1AD3\n"
                        f"55 {pc(end.END+3)} 32 0000 040E\n")
            (before/"sinon/steps.tsv").write_text(trace(self.previous,0))
            expected = trace(self.scene,14)
            def compare(text):
                (after/"sinon/steps.tsv").write_text(text)
                return ending_check.compare_steps(before,after,self.previous,self.scene)
            self.assertEqual(compare(expected),{"1AD3":47})
            for old,new in ((" AC "," AB "),("34 ","35 "),("47 ","48 "),("55 ","56 "),("040E\n47","0309\n47")):
                with self.subTest(change=old), self.assertRaises(ValueError):
                    compare(expected.replace(old,new))
