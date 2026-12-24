"""Controller inputs, trace integrity and an offline candidate for the camp."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest

from tools import core_boot as core, field_dialogue as field, regression as r, sfc, window_batch, windows


class FieldDialogue(unittest.TestCase):
    def test_controller(self):
        for hero,downs in (("julian",0),("mikhail",2),("khalid",3)):
            self.assertEqual(sum(field.press(t,hero)==core.DOWN for t in range(300,500)),downs*4)
        for hero,tick in field.WALK.items():
            self.assertEqual(field.press(tick,hero),core.RIGHT)
            self.assertEqual(field.press(tick+128,hero),core.UP)
            self.assertEqual(field.press(field.FIGHTS[hero][0],hero),core.UP)
            self.assertEqual(field.press(12000,hero),core.A)

    def test_six_lines_eleven_visits(self):
        pages = [line for hero in field.HEROES for line in field.shots(hero).values() if line.isdigit()]
        self.assertEqual(len(pages),11)
        self.assertEqual(set(pages),set(field.LINES))
        self.assertEqual(field.LINES["61751"],("859",16,79))
        self.assertEqual(field.LINES["61876"],("85A",48,31))
        self.assertEqual(sum(len(field.shots(h)) for h in field.HEROES),23)

    def test_reject_wrong_transition(self):
        pilot = {5500:("845","24E"),6060:("852","24E"),9664:("B3B","262")}
        field.route_check("mikhail",pilot,pilot)
        for bad in ({5500:("845","24E"),6061:("852","24E"),9664:("B3B","262")},
                    {**pilot,9664:("B3B","250")}):
            with self.assertRaises(ValueError):
                field.route_check("mikhail",pilot,bad)

    def test_truncated_or_skipped_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"trace.tsv"
            for gap in ("","5502 845 24E 248 168 FC1300 1399 1\n"):
                path.write_text("5500 845 24E 248 168 FC1300 1399 1\n"+gap)
                with self.assertRaises(ValueError):
                    field.parse(path.parent,"mikhail")

    def test_clear_after_pause_candidate(self):
        """Check the unshipped 61099 layout against the stock instructions."""
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cells, = db.execute("SELECT en_cells FROM messages WHERE line=61099").fetchone()
        rom = r.rom_bytes()
        a,b = next((i,j) for n,_,i,j in sfc.event_ranges(rom) if n==0x852)
        ops = windows.decode(rom,a,b)
        first,stop = 0x3C27FD,0x3C2829
        self.assertEqual(rom[stop:stop+3],bytes.fromhex("2C 4F 40"))
        count = sum(first<=pc<stop for pc in ops)
        self.assertEqual(count,38)
        page = window_batch.compile_line(sfc.symbols(json.loads(cells)),SimpleNamespace(width=14,height=4),count)
        self.assertEqual([row["pixels"] for row in page["rows"]],[214,201,131])
        self.assertEqual(page["padding"],1)
        item = dict(page,offset="3C27FD",stop="3C2829")
        blob = window_batch.assemble(rom,ops,[item])
        self.assertEqual(len(blob),b-a+131)
        self.assertEqual(blob[stop-a+131:],rom[stop:b])
