"""Full-event checks independent of the shorter tavern exchange fixtures."""
from contextlib import closing
import sqlite3
import unittest

from tools import regression as r, sinon, tavern


class Sinon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.raw = cls.rom[sinon.START:sinon.END]
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.mapping = {bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")}
            cls.refs = sinon.references(db,cls.mapping)
            cls.image,cls.layout = sinon.reassemble(db,cls.rom)

    def test_rebuild_from_steam_and_database(self):
        program = sinon.decode(self.raw,self.mapping)
        self.assertEqual(sinon.assemble(program,self.mapping),(self.raw,self.layout))
        self.assertEqual(self.image,self.rom)
        self.assertEqual(len(program),94)
        self.assertEqual(sum(n for _,n,i in self.layout if i.op=="speech"),337)
        self.assertEqual([i.args for i in program if i.op=="speech"],self.refs)
        self.assertEqual(sum(tokens.count("*pause") for tokens in self.refs),14)
        self.assertEqual(self.refs[3:5],[("*NPCname $03",),("ト","ム")])
        self.assertEqual([s for group in self.refs for s in group if s.startswith("*place")],
                         ["*place $19","*place $09","*place $08"])

    def test_reject_damaged_commands_and_glyph_conflicts(self):
        for data in ("4F","48 00 00","48 00 03 01","33 32 CC 08","3B","4A","22","4F FF"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                sinon.decode(bytes.fromhex(data),self.mapping)
        with self.assertRaisesRegex(ValueError,"Conflicting"):
            sinon.decode(self.raw,{**self.mapping,b"\x22\xd8":"?"})
        for pos in (0x3C19B3,0x3C1A6E,0x3C1A76,0x3C1B62):
            bad = bytearray(self.raw)
            bad[pos-sinon.START] ^= 1
            with self.subTest(pos=pos), self.assertRaisesRegex(ValueError,"branches"):
                sinon.assemble(sinon.decode(bytes(bad),self.mapping),self.mapping)

    def test_wrong_source_controls_and_stored_instructions_fail(self):
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as src, \
             closing(sqlite3.connect(":memory:")) as db:
            src.backup(db)
            for line,old,new in [(59844,"*place $09","*place $19"),(59872,"*pause","*newline"),
                                 (59891,"*pause","*NPCname $00")]:
                db.execute("UPDATE messages SET en_cells=replace(en_cells,?,?) WHERE line=?",(old,new,line))
                with self.subTest(line=line), self.assertRaisesRegex(ValueError,"Review"):
                    sinon.references(db,self.mapping)
                db.rollback()
            db.execute("UPDATE event_instructions SET arguments='[9]' WHERE offset=0x3C1999")
            with self.assertRaisesRegex(ValueError,"program changed"):
                sinon.reassemble(db,self.rom)

    def test_all_instructions_reached_and_correct_name_sources(self):
        sources = {"julian":"TTTP","thomas":"PTT","sarah":"TP","ellen":"PTPT",
                   "monika":"TTTT","khalid":"TTTT"}
        seen = set()
        for hero,(_,actor,_) in tavern.ROUTES.items():
            steps = list(sinon.expected_steps(self.rom,self.layout,actor))
            seen.update(int(s[:6],16)-0xC00000 for s in steps if s.startswith("FC"))
            self.assertEqual("".join(s[0].upper() for s in steps if s in ("table","player")),sources[hero])
            self.assertEqual(steps[-1],{"thomas":"FC1A72 33","sarah":"FC1A6D 33"}.get(hero,"FC1B60 32"))
            self.assertEqual(sum(s.startswith("capture") for s in steps),7 if actor in (2,3) else 15)
        self.assertTrue({p for p,_,_ in self.layout} <= seen)

    def test_reject_wrong_name_source_place_expansion_or_capture_frame(self):
        steps = list(sinon.expected_steps(self.rom,self.layout,0))
        times = [10*i if not s.startswith("capture") else 10*i-4 for i,s in enumerate(steps)]
        rows = [f"{t} {s}" for t,s in zip(times,steps)]
        self.assertEqual(len(sinon.verify_trace(rows,self.rom,self.layout,"julian")),15)
        for step,wrong in [("player","table"),("7ED56D A5","7ED56D A1"),("capture 1A63","capture 1A63")]:
            i = steps.index(step)
            changed = rows.copy()
            changed[i] = f"{times[i]+1} {wrong}"
            with self.subTest(step=step), self.assertRaises(ValueError):
                sinon.verify_trace(changed,self.rom,self.layout,"julian")
