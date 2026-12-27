import unittest
from unittest.mock import patch

from tools import field_progress as field, project_progress


class FieldProgress(unittest.TestCase):
    def test_comparable_source_lengths(self):
        self.assertEqual(field.longer_records([14738, 56084, 56084, 56157]), {56084})
        with self.assertRaisesRegex(ValueError, 'Missing English source'):
            field.longer_records([-1])

    def test_distinct_ids_and_unchanged_checkpoint(self):
        base = field.Coverage.from_tracker({'events': [
            {'event': '012', 'translated': [[101], [101]]},
            {'event': '01A', 'translated': []},
        ]})
        trial = base.extend(([0x12, 0x1A], [101, 102]), ([0x1A], [102]))
        self.assertEqual(base.totals(), (1, 1))
        self.assertEqual(trial.totals(), (2, 2))
        self.assertEqual(trial.scripts, {0x12, 0x1A})

    def test_menu_only_build(self):
        c=field.Coverage(frozenset([2]), frozenset([5]))
        history=[field.Milestone(name,c,'gallery.html','Changes')for name in ('First','Second')]
        page=field.dashboard(history,(0,0,0,0))
        self.assertIn('Field coverage is unchanged since First.',page)
        self.assertNotIn('gained <b>0',page)

    def test_candidates_are_disjoint_and_preserve_script_order(self):
        coverage = field.Coverage(frozenset([12]), frozenset([0xABC]))
        def row(line, event='A10', fit='9x3', issues=()):
            return dict(line=line, event=event, trials={fit: {'pages': [[]]}} if fit else {},
                        issues=issues)
        rows = [row(12), row(14), row(13), row(15, 'ABC'), row(16, fit='14x4'),
                row(17, issues=['choice']), row(18, fit=None)]
        groups = field.group_candidates(rows, coverage)
        self.assertEqual(groups, {
            'Fits 9 × 3': {0xA10: [14, 13]},
            'Partly covered script': {0xABC: [15]},
            'Fits 14 × 4 only': {0xA10: [16]},
            'Controls or glyphs': {0xA10: [17]},
            'Needs layout work': {0xA10: [18]},
        })
        self.assertEqual(coverage.totals(), (1, 1))

    def test_estimate_can_move_independently_of_evidence(self):
        with patch.object(project_progress, 'AREAS', [('Test', 100, 46, '', '')]):
            self.assertIn('45–50%', project_progress.overview())
        with patch.object(project_progress, 'AREAS', [('Test', 100, 120, '', '')]):
            with self.assertRaises(ValueError):
                project_progress.overview()


class ScriptInventory(unittest.TestCase):
    def test_three_character_exceptions_and_prior_credit(self):
        groups = field.original_inventory({0xb70,0xb74,0x101})
        self.assertEqual(sum(map(len,groups.values())),3072)
        self.assertEqual(groups['credited'],{0xb70,0xb74,0x101})
        self.assertIn(0x102,groups['indexed'])
        self.assertIn(0x803,groups['unconfirmed'])
        self.assertIn(0xb75,groups['helpers'])
        self.assertIn(0x85d,groups['inspect'])
        self.assertEqual(len(set().union(*groups.values())),3072)
