from unittest import TestCase
from tools import redwood_formation as t


class FormationPair(TestCase):
    def test_text_and_size(self):
        self.assertEqual([t.menu.latin.compose(x,t.menu.batch.FONT)[1] for x in t.LABELS],[65,40])
        self.assertEqual([t.menu.latin.compose(t.PREFIX+x,t.menu.batch.FONT)[1] for x in t.LABELS],[151,126])
        self.assertEqual(len(t.edits((t.skill.ROOT/'test.sfc').read_bytes())[-1][1]),1408)

    def test_both_choices(self):
        data=t.verify()
        for i,mode in enumerate(('normal','other')):
            self.assertEqual(data[mode]['selected'],t.LABELS[i])
            self.assertEqual(data[mode]['states'],2681)
            self.assertEqual(data[mode]['snapshots'],46)
            self.assertEqual(data[mode]['stages'],18)

    def test_source_guard(self):
        with self.assertRaises(ValueError):
            t.apply((t.skill.redwood.ROOT/'test.sfc').read_bytes())
