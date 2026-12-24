"""Keep Sarah's name, the two pauses and the automatic walk in event 84A."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from tools import arrival, combined, kitchen, kitchen_check, latest, lettering, opening_fit
from tools import regression as r, sinon, tavern


class Kitchen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args,cls.old,cls.new,cls.previous,cls.scene = kitchen_check.cartridges()
        cls.rom = cls.args[0]
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            db.backup(cls.db)
        _,cls.layout = sinon.reassemble(cls.db,cls.rom)

    def test_kitchen_export(self):
        image,_,_,info = self.new
        self.assertEqual(r.sha(image),"0078a8f7e667ac6b7a321e97c9d69b497118f187f61be8f2176b0a4ae275300d")
        self.assertEqual(info["checksum"],"8491")
        self.assertEqual(info["events"]["84A"],dict(start="FCE400",end="FCE783",size=899))
        self.assertEqual(info["directory"]["unchanged"],3068)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            latest.export(self.rom,image,info,dest)
            self.assertEqual((dest/latest.ROM).read_bytes(),image)
            ips = (dest/latest.PATCH).read_bytes()
            self.assertEqual(len(ips),6385)
            self.assertEqual(r.sha(ips),"060c7822381fcd8a07ea6b16e2ed8dcae788305239bc435f617f02be7dd71834")
            self.assertEqual(latest.apply(self.rom,ips),image)

    def test_only_reviewed_runs_change(self):
        s = self.scene
        image = self.new[0]
        self.assertEqual(self.new[3]["glyphs"],42)
        self.assertEqual(image[sinon.START:sinon.END],self.rom[sinon.START:sinon.END])
        for event,meta in self.old[3]["events"].items():
            start = int(meta["start"],16)-0xC00000
            end = s.at(kitchen.COMMA) if event=="84A" else start+meta["size"]
            self.assertEqual(image[start:end],self.old[0][start:end])
        for start,size in ((0x2DD000,42*64),(0x3A5A00,128+42)):
            self.assertEqual(image[start:start+size],self.old[0][start:start+size])
        for start,end in ((kitchen.TURNS,kitchen.QUESTION),(kitchen.SECOND,kitchen.MOVING),
                          (kitchen.WALK,sinon.END)):
            self.assertEqual(image[s.at(start):s.at(end)],self.rom[start:end])
        self.assertEqual(image[s.at(kitchen.WAIT):s.at(kitchen.WAIT)+2],b"\x2B\x20")

    def test_full_row_avoids_double_scroll(self):
        s = self.scene
        first,second = s.at(kitchen.FIRST),s.at(kitchen.SECOND)
        self.assertEqual((first,second),(0x3CE5DF,0x3CE622))
        self.assertEqual(self.new[0][first:first+4],b"\x2C\x4E\x01\x50")
        self.assertEqual(self.new[0][second],0x2C)
        self.assertEqual([len(t) for _,_,t in s.runs],[2,9,15,14])
        self.assertEqual(s.runs[2][-1][8],b"\x24")
        self.assertEqual(len(s.kitchen_indices),128)
        self.assertLess(max(s.kitchen_indices),42)

    def test_sarah_buffer_and_both_exits(self):
        for hero,(_,actor,_) in tavern.ROUTES.items():
            for custom in ((True,False) if hero=="sarah" else (False,)):
                steps = list(sinon.expected_steps(self.rom,self.layout,actor,custom_sarah=custom))
                translated = list(self.scene.translate_steps(steps))
                self.assertEqual(len(translated),len(steps))
                pos = translated.index("FCE59A 4A")
                self.assertEqual(translated[pos+1],"player" if hero=="sarah" else "table")
                name = opening_fit.CUSTOM if custom else b"\x8C\xA8"
                self.assertEqual(translated[pos+2:pos+2+len(name)],
                                 [f"{0x7ED56D+i:06X} {v:02X}" for i,v in enumerate(name)])
                self.assertEqual([s for s in translated if s.startswith("capture")],
                                 [s for s in steps if s.startswith("capture")])
                for row in translated:
                    if row.startswith("FC"):
                        addr,code = row.split()
                        self.assertEqual(self.new[0][int(addr,16)-0xC00000],int(code,16))
                self.assertEqual(translated[-1],{"sarah":"FCE68D 33","thomas":"FCE692 33"}.get(hero,"FCE780 32"))

    def test_review_changed_steam_text(self):
        for line,token in ((59793,"*NPCname $02"),(59803,"*pause"),(59803,"rustling"),(59818,"kitchen")):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError,"Steam"), self.db:
                self.db.execute("UPDATE messages SET en_cells=replace(en_cells,?,'changed') WHERE line=?",
                                (token,line))
                kitchen.english(self.db)
        with self.assertRaisesRegex(ValueError,"Sarah"), self.db:
            self.db.execute("UPDATE slots SET archive_en='Sara' WHERE category='characters' AND slot=2")
            kitchen.english(self.db)

    def test_reject_bad_layout_and_placement(self):
        s = self.scene
        for i in range(5):
            words = tuple(t+"W" if i==j else t for j,t in enumerate(s.words))
            with self.assertRaisesRegex(ValueError,"widths"):
                kitchen.compile_event(self.rom,self.previous,words,lettering.EXCHANGE)
        for pos in (kitchen.TURNS,arrival.TARGET+898):
            bad = bytearray(self.rom)
            bad[pos] ^= 1
            with self.assertRaises(ValueError):
                kitchen.compile_event(bad,self.previous,s.words,lettering.EXCHANGE)
        with self.assertRaisesRegex(ValueError,"replaced"):
            s.at(kitchen.QUESTION+1)
        with self.assertRaisesRegex(ValueError,"exchange"):
            combined.build(*self.args,kitchen_lines=s.words)

    def test_reject_shifted_pause_and_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            before,after = (Path(tmp)/key for key in ("before","after"))
            for d in (before,after):
                (d/"sinon").mkdir(parents=True)
            (before/"sinon/steps.tsv").write_text(
                "40 FCE5CC 24 0040 0309\n48 FCE5D3 2C 0040 0309\n54 capture 1A30\n")
            rows = "42 FCE606 50 0040 0309\n48 FCE622 2C 0040 0309\n54 capture 1A30\n"
            def compare(data):
                (after/"sinon/steps.tsv").write_text(data)
                kitchen_check.compare_steps(before,after,self.previous,self.scene)
            compare(rows)
            for old,new in (("42 ","40 "),("0040","0000"),("48 ","49 "),("54 ","55 "),("622","621")):
                with self.assertRaises(ValueError):
                    compare(rows.replace(old,new))
