"""Keep automated coverage and space estimates separate from verified translations."""
from collections import Counter
import unittest

from tools import build, feasibility as f


class FeasibilityTests(unittest.TestCase):
    def test_markers_are_distinct_from_numbers_and_missing_prose(self):
        for marker in ("@3111", "@3773@@"):
            self.assertIn("reference_token", build.flags(["例"], [marker]))
        self.assertEqual(f.source_flags(["・100,000"]), [])
        self.assertEqual(f.source_flags(["Meet @ noon"]), [])
        self.assertIn("japanese_in_english", build.flags(["例"], ["Test名"]))
        self.assertIn("no_english_text", build.flags(["例"], ["*NPCname $00", "*pause"]))

    def test_intersections_include_both_owners_but_not_adjacent_spans(self):
        spans = [(10, 20, 1), (11, 4, 2), (29, 1, 3), (30, 2, 4), (34, 3, 5), (34, 4, 6)]
        self.assertEqual(f.overlapping(reversed(spans)), {1, 2, 3, 5, 6})

    def test_one_reason_per_unique_hit(self):
        self.assertEqual(f.priority({"no_english_text", "directives_differ"}), "no_english_text")
        self.assertEqual(f.priority({"reflow", "directives_differ"}), "directives_differ")
        self.assertEqual(f.priority({"overlap", "reflow"}), "overlap")
        self.assertEqual(f.priority({"new_flag"}), "other_flag")

    def test_storage_uses_encoded_commands_and_excludes_unknowns(self):
        self.assertEqual(f.budget(["Hi ", "*NPCname $02", "*newline", "A", "*pause"]), 8)
        for cells in (["*unknown"], ["*place $10"], ["Bun{e}"], ["é"]):
            self.assertIsNone(f.budget(cells))
        sizes = Counter()
        for length in (None, 8, 9, 4):
            f.measure(sizes, 8, length)
        self.assertEqual(dict(sizes), {"modeled":3, "over":1, "sfc_bytes":24, "model_bytes":21, "excess":1})
