"""The third encounter is a separate test image on top of the staged Hemlock."""
from unittest import TestCase
from tools import hemlock_third as t


class RecruitmentIntegration(TestCase):
    def test_overlay_requires_the_balanced_reader(self):
        with self.assertRaisesRegex(ValueError,'Hemlock parent'):
            t.build((t.h.ROOT/'test.sfc').read_bytes())
        candidate=t.build((t.h.FINAL/'test.sfc').read_bytes())
        self.assertEqual(t.r.sha(candidate),t.SHA)
        self.assertEqual(len(t.third.p.x.markers(candidate)),2352)
        self.assertNotEqual(t.SHA,t.h.BALANCED)

    def test_replays_and_live_rolls(self):
        result=t.verify()
        self.assertEqual(result['routing'],dict(slots=3072,bank53=2352,bank55=391,samples=229379))
        self.assertEqual((len(result['steam']),result['events']),(23,18))
        self.assertEqual(set(result['records']),set(t.third.MODES))
        self.assertEqual(sum(v['frames'] for v in result['records'].values()),51006)
        self.assertEqual(sum(v['pictures'] for v in result['records'].values()),195)
        for i in range(8):
            end=(t.ROOT/f'roll{i}/w21950.bin').read_bytes()
            self.assertEqual((end[0xf319],end[0xf080]),(2,33+i))
        self.assertEqual((t.ROOT/'2/w21950.bin').read_bytes()[0xf319],1)
