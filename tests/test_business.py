"""Business text lookup, packed currency and replay guardrails."""
import json
import sqlite3
import unittest
from contextlib import closing
from unittest.mock import patch

from tools import business as b, latin, lettering, regression as reg


class BusinessTests(unittest.TestCase):
    def test_reviewed_candidates_and_references(self):
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            b.verify_db(db)
        refs = json.loads((reg.TEST/"business.json").read_text())
        self.assertEqual(set(refs), {"business", "business-english"})
        for group in refs.values():
            self.assertEqual(set(group), set(b.SHOTS.values()))
            self.assertEqual(len(set(group.values())), 9)

    def test_bold_in_mode_five_company_slots(self):
        # Eight 16-pixel cells per name. Menu text has no dialogue outline.
        face = lettering.DIALOGUE
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            rows = db.execute("""SELECT slot, archive_en FROM slots
                                 WHERE category='companies' AND status='consistent'""").fetchall()
            label, = db.execute("SELECT en FROM strings WHERE category='system' AND id=960").fetchone()
        self.assertEqual(len(rows), 159)
        widths = {}
        for slot, text in rows:
            self.assertTrue(set(text)<=face.keys(),text)
            widths[slot] = latin.compose(text, face)[1] - 2
            self.assertLessEqual(widths[slot], 128, slot)
        self.assertEqual(len(widths),159)
        self.assertEqual(max(widths.items(),key=lambda item:item[1]),(105,110))
        self.assertEqual(widths[18], 105)
        self.assertEqual(widths[19], 98)
        self.assertEqual(widths[142], 104)
        self.assertEqual(widths[29], 103)
        self.assertEqual(latin.compose(label, face)[1] - 2, 44)
        self.assertLessEqual(latin.compose(label, face)[1] - 2, 80)

    def test_wrong_bank_slot_or_length_fails(self):
        rom = reg.rom_bytes()
        for good in ("company 89 FD431E 14", "message 308 FD89EF 16", "message 376 FD8E4B 23"):
            b.render(rom, "japanese", good)
        for bad in ("company 90 FD431E 14", "company 89 FC431E 14", "message 308 FD89EF 15",
                    "message 309 FD89EF 16", "message 536 FD89EF 16"):
            with self.assertRaises(ValueError):
                b.render(rom, "japanese", bad)

    def test_fees_cursor_and_capital_are_independent(self):
        selection = "100000 2 89 204000 00020400 F600F600 E3E0F8F0 00590001"
        b.state("fisheries", selection, "japanese")
        for index, wrong in enumerate(("79600", "1", "88", "20400", "00204000", "00020A00")):
            fields = selection.split()
            fields[min(index,4)] = wrong
            with self.assertRaises(ValueError):
                b.state("fisheries", " ".join(fields), "japanese")

    def test_estimate_is_not_a_bid(self):
        funds = "100000 255 89 204000 00020400 00141688 00000000 00086000"
        raised = "100000 128 89 204000 00020400 00141688 00083076 00000200"
        b.state("funds", funds, "japanese")
        b.state("raised", raised, "japanese")
        for wrong in (funds, raised.replace("83076","86000"), raised.replace("83076","92532")):
            with self.assertRaisesRegex(ValueError, "bids"):
                b.state("raised", wrong, "japanese")

    def test_render_must_occur_in_the_correct_window(self):
        rows = [(0,"sram","8192"), (771,"request","800 00"), (832,"request","846 00"),
                (832,"redirect","ACB 10"), (833,"request","AE2 10"), (859,"trade","0A 01")]
        for frame, name in b.SHOTS.items():
            rows.extend((frame-1,"render",token) for token in b.REQUIRED[name].split())
            rows.extend([(frame,"screen",name), (frame,"state","sample")])
        rows.append((2220,"done","raised"))
        with patch.object(b,"render",side_effect=lambda rom,v,t: t), patch.object(b,"state"):
            b.verify(rows, b"", "japanese")
            for missing in ((1679,"render","m376"), (2220,"state","sample"), (832,"redirect","ACB 10")):
                with self.assertRaises(ValueError):
                    b.verify([r for r in rows if r != missing], b"", "japanese")
