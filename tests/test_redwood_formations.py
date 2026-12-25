from unittest import TestCase
from tools import redwood_formations as t


class FormationGroups(TestCase):
    def test_records(self):
        data=t.reference(t.source())
        self.assertEqual(set(data),{*range(11),*range(16,20),24,25,26,31})
        self.assertEqual(len({v[1] for v in data.values()}|set(t.pair.LABELS)),16)
        self.assertEqual(data[31][2],'1-Person Form: Free For All')
        self.assertEqual(data[8][2],"5-Person Form: Tiger's Ferocity")
        for _,label,title,cells,_ in data.values():
            for text,width in zip((label,title),t.WIDTHS[cells]):
                self.assertLessEqual(t.pair.menu.latin.compose(text,t.pair.menu.batch.FONT)[1],width)

    def test_storage(self):
        src=t.source()
        edits=t.edits(src)
        self.assertEqual([off for off,_ in edits],list(t.pair.HOOKS)+[0x5a7000,0x5a7400,0x5a7600,0x5a7800])
        self.assertEqual(edits[-1][0]+len(edits[-1][1]),0x5acc80)
        self.assertEqual(t.r.sha(t.apply(src)),t.SHA)
        with self.assertRaises(ValueError):
            t.apply((t.pair.skill.ROOT/'test.sfc').read_bytes())

    def test_recordings(self):
        data=t.verify()
        self.assertEqual(data['n6']['choices'],list(range(11)))
        self.assertEqual(data['six']['slots'],[0,2,9,10])
        self.assertEqual(sum(row['states'] for row in data.values()),22888)
        self.assertEqual(sum(row['snapshots'] for row in data.values()),164)
        self.assertEqual(sum(row['stages'] for row in data.values()),530)
        self.assertEqual(sum(row['beam_writes'] for row in data.values()),40793)
        self.assertEqual(max(data[m]['max_clock_delta'] for m in t.CASES),196)
