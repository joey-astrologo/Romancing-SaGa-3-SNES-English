"""Real source and failure paths for the event 846 layout study."""
from contextlib import closing
import json
import sqlite3
import unittest

from tools import cartridge, font, latin, opening, opening_fit as fit, regression as reg


class OpeningFitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            _, cls.layout = opening.reassemble(db, cls.rom)
            cls.study = fit.measure(db, cls.rom, cls.layout)
            cls.windows = cls.study["windows"]

    def test_alignment_and_minimum_rows(self):
        self.assertEqual(tuple(self.windows), tuple(reg.DIALOGUE))
        for key, (line, offset, size, _) in reg.DIALOGUE.items():
            w = self.windows[key]
            self.assertEqual((w["line"], int(w["offset"], 16), w["original_bytes"]), (line, offset, size))
        self.assertEqual([w["minimum_rows"] for w in self.windows.values()], [2,4,2,3,3,2,2])
        self.assertEqual(self.windows["ellen"]["widths"], [[131], [97,84,87]])
        self.assertEqual(self.windows["laughter"]["pages"][0][0], "")
        self.assertEqual(sum(len(w["pages"]) for w in self.windows.values()), 8)

    def test_exact_boundaries_and_no_split_words(self):
        self.assertEqual(fit.width("W"*15+"N"), 144)
        self.assertEqual(fit.wrap("W"*15+"N"), ["W"*15+"N"])
        for text in ("W"*16, "漢", "a  b", "{name}", ""):
            with self.assertRaises(ValueError):
                fit.wrap(text)
        for w in self.windows.values():
            for page in w["widths"]:
                self.assertLessEqual(max(page), 144)
                self.assertLessEqual(len(page), 3)

    def test_dynamic_name_is_retained_in_both_layouts(self):
        w = self.windows["name_token"]
        raw = " ".join(w["pages"][0])
        self.assertEqual(raw, " ".join(row for page in w["shared"] for row in page))
        self.assertEqual(raw.count(fit.SLOT), 1)
        self.assertEqual(w["default_advance"], 30)
        self.assertEqual(w["custom_advance"], 112)
        self.assertEqual(w["max_advance"], 65)
        self.assertEqual((w["wide_latin_rows"], w["longest_rows"]), (4,4))
        for size in (1,30,65,66,72,112):
            rows = fit.wrap(raw,size)
            self.assertEqual(len(rows), 3 if size <= 65 else 4)
            self.assertEqual(" ".join(rows), raw)
        self.assertEqual(fit.budget([[fit.SLOT]]), (3,3))
        with self.assertRaisesRegex(ValueError, "independent"):
            fit.budget(w["pages"])

    def test_reject_changed_controls(self):
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            offset, size, ins = next(r for r in self.layout if r[0] == 0x3C1509)
            cells = db.execute("SELECT ja_cells FROM messages WHERE line=59231").fetchone()[0]
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE messages(line,ja_cells,en_cells)")
            db.execute("CREATE TABLE event_instructions(line,event_id,offset,size,opcode)")
            db.execute("INSERT INTO event_instructions VALUES(59231,?,?,?,'speech')", (opening.EVENT,offset,size))
            for bad in (["*NPCname $03","*pause"], [fit.NAME], [fit.NAME,"*pause","*pause"]):
                db.execute("DELETE FROM messages")
                db.execute("INSERT INTO messages VALUES(59231,?,?)", (cells,json.dumps(bad)))
                with self.assertRaisesRegex(ValueError, "controls"):
                    fit.source(db,59231,offset,size,ins)

    def test_storage_and_unchanged_room_alphabet(self):
        self.assertEqual(len(cartridge.ALPHABET), 23)
        self.assertEqual(self.study["added"], sorted("!'-HILSTbgkly"))
        self.assertEqual(self.study["font_bytes"], 2340)
        self.assertEqual(self.study["extra_font_bytes"], 845)
        self.assertEqual([self.study[k] for k in ("fixed_bytes","flat_event","block_event")], [321,666,879])
        self.assertEqual(self.study["fc_bytes"], 3415)
        # A final outline extending to x=16 requires a second block.
        with self.assertRaisesRegex(ValueError, "overflow"):
            list(cartridge.encode_blocks("WC", 1, latin.OPENING))

    def test_all_glyphs_and_panels_fit(self):
        for char in latin.OPENING:
            if char != " ":
                pixels, _ = latin.compose(char, latin.OPENING)
                self.assertEqual(len(font.tiles(pixels, 1)),64)
        for renamed in (False,True):
            plan = fit.previews(self.study, self.rom, renamed)
            for _, panels in plan.values():
                self.assertLessEqual(len(panels), 2)
                for origin, rows in panels:
                    self.assertLessEqual(origin%32+18,32)
                    self.assertEqual(len(rows), 3)
                    for row in rows:
                        self.assertEqual(len(font.tiles(row,9)),576)

    def test_preview_holds_are_disjoint_and_inside_pauses(self):
        # The normal replay checks the first Japanese caption on frame 1300.
        for renamed in (False, True):
            plan = fit.previews(self.study, self.rom, renamed)
            last = 1944 if renamed else 1300
            for key, (frame, _) in plan.items():
                self.assertGreater(frame-fit.hold_frames(key), last)
                last = frame
            if not renamed:
                self.assertEqual(plan["julian"][0]-fit.hold_frames("julian"), 1302)
                self.assertEqual(plan["julian"][0], 1308)

    def test_japanese_cursors_and_name_expansion(self):
        for renamed,count in ((False,106),(True,112)):
            trace = list(fit.glyph_trace(self.rom,self.layout,renamed))
            self.assertEqual(len(trace),count)
            self.assertTrue(all(row[3]==0x309 for row in trace))
            self.assertEqual(trace[0], (0x1432,0x229F,0,0x309,0,0x2A2C,0))
            name = bytes(row[1] for row in trace if 0xD56E <= row[0] <= 0xD575)
            self.assertEqual(name, fit.CUSTOM if renamed else bytes.fromhex("8CA8"))
