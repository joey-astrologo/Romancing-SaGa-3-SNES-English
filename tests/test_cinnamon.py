from unittest import TestCase
from tools import cinnamon as c, pidona_inn


class CinnamonStudy(TestCase):
    def test_controls(self):
        v=c.verify()
        self.assertEqual(v['sha256'],c.REPAIR)
        self.assertFalse(v['before']['corrected'])
        self.assertTrue(v['after']['corrected'])
        self.assertEqual(v['after']['skills']['equipment']['corrected_frames'],(2940,3120,3180))
        self.assertEqual(v['after']['skills']['direct']['corrected_frames'],())
        self.assertEqual(len(v['after']['formations']),8)
        self.assertEqual(v['street']['frames'],27240)
        self.assertEqual(v['street']['routing']['bank53'],2577)
        self.assertEqual(v['battle']['panel']['margins'],[31,32])
        self.assertEqual(v['phases'],dict(samples=27,phases=4,runs=8))

    def test_pidona_quest(self):
        v=pidona_inn.verify()
        self.assertEqual(v['lines'],[40257,40275,40277,40279,40928])
        ordinary,special,poor,leave=[v['cases'][k] for k in pidona_inn.MODES]
        self.assertFalse(ordinary['assisted'])
        self.assertTrue(all(row['assisted'] for row in (special,poor,leave)))
        self.assertEqual(ordinary['final'][0],'006')
        self.assertEqual(special['final'][0],'305')
        self.assertEqual(poor['events'][-1],'884')
        self.assertEqual(leave['events'][-1],'86C')
        self.assertEqual(poor['release'],leave['release'])
