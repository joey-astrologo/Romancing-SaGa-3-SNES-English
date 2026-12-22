"""Guards for the split text and independently selected continuation in event 84A."""
from contextlib import closing, redirect_stdout
import io
import json
import sqlite3
import unittest

from tools import regression, review, tavern


def cells(heroes, japanese):
    result = []
    for route in heroes:
        tag = "monica" if route == "monika" else route
        address = "*NPCname $03" if route == "thomas" else ("トム" if japanese else "Tom")
        result += ["*" + tag, address, ";ignored", "、" if japanese else ", ", "*NPCname $01"]
        if japanese:
            result += ["う" * 13]
        result.append("*end" + tag)
    return result + ["*pause"]


class TavernChecks(unittest.TestCase):
    def test_pair_by_tag_even_when_columns_disagree_on_order(self):
        ja = cells(tavern.ROUTES, True)
        en = cells(reversed(tavern.ROUTES), False)
        mapping = {b"1":"ト", b"2":"ム", b"3":"、", b"4":"う"}
        variants = list(tavern.variants(ja, en, mapping))
        self.assertEqual(len(variants), 6)
        for hero, _, english, start, head, tail in variants:
            if hero == "thomas":
                self.assertEqual((start, head, english[0]), (0x3C19B6, b"J\x03", "*NPCname $03"))
            else:
                self.assertEqual((start, head, english[:3]), (0x3C19BA, b"12", list("Tom")))
            self.assertEqual(tail, b"3J\x01" + b"4"*13 + b",")

    def test_reject_duplicate_missing_or_malformed_alternatives(self):
        good = cells(tavern.ROUTES, True)
        for bad in (good[:-1], good[1:], good[:-2]+["*pause"], ["*julian"]+good,
                    cells(["julian"], True), cells([*tavern.ROUTES,"julian"], True)):
            with self.assertRaises(ValueError):
                tavern.split(bad)

    def test_reject_flattened_variable_and_changed_english(self):
        ja = cells(tavern.ROUTES, True)
        en = cells(tavern.ROUTES, False)
        for token, replacement in (("*NPCname $03", "Tom"), ("*NPCname $01", "Ellen"),
                                   ("Tom", "Thomas")):
            bad = en.copy()
            bad[bad.index(token)] = replacement
            with self.assertRaises(ValueError):
                list(tavern.variants(ja, bad, {b"1":"ト", b"2":"ム", b"3":"、", b"4":"う"}))

    def test_caller_name_bytes_and_next_branch_are_checked(self):
        label = "tavern-thomas"
        rom = bytes(0x3C2000)
        expected = tavern.expected_trace(label, rom)
        for item in (("caller", "84A 849 FC192A 03"), ("source", "player"),
                     ("read", "7ED574 85"), ("gate", "1A72 AC"), ("event", "84B")):
            bad = expected.copy()
            bad.remove(item)
            rows = [(0,"sram","8192")] + [(1,*row) for row in bad] + [(2,"done","1")]
            with self.assertRaises(ValueError):
                tavern.verify(label, rows, rom)

    def test_english_search_keeps_both_contexts_of_a_repeated_line(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE messages(ja,line,label,en,kind,status,flags)")
            db.executemany("INSERT INTO messages VALUES (?,?,?,?,?,?,?)", [
                ("同じ", 9, "a", "Same", "text", "ambiguous", ""),
                ("同じ", 14, "b", "Alike", "text", "ambiguous", ""),
                ("同じ", 27, "c", "Choice", "choice", "ambiguous", ""),
                ("同じ", 39, "d", "⏸", "text", "ambiguous", "no_english_text"),
                ("別", 42, "e", "Alike", "text", "no_hit", ""),
            ])
            output = io.StringIO()
            with redirect_stdout(output):
                review.show_repeated(db, "ALIKE", 1)
            self.assertIn("9 · a · Same", output.getvalue())
            self.assertIn("14 · b · Alike", output.getvalue())
            self.assertNotIn("27 ·", output.getvalue())
            self.assertNotIn("39 ·", output.getvalue())
            self.assertNotIn("42 ·", output.getvalue())

    def test_same_request_can_lead_to_a_different_conversation(self):
        refs = json.loads((regression.TEST/"dialogue.json").read_text())
        julian = refs["tavern-julian"]
        self.assertEqual(julian, refs["tavern-khalid"])
        self.assertEqual(julian, refs["tavern-monika"])
        for key in ("request", "answer"):
            self.assertEqual(julian[key], refs["tavern-sarah"][key])
            self.assertEqual(len({refs["tavern-"+h][key] for h in ("julian","thomas","ellen")}), 3)
        self.assertNotEqual(julian["follow"], refs["tavern-sarah"]["follow"])
