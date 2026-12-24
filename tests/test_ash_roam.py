"""Sensitivity of forest contact to two independently timed menu presses."""
import unittest
from tools import ash_roam as a, ash_exit_report as e


class Timing(unittest.TestCase):
    def test_offsets(self):
        pairs=a.schedule(120,True)
        self.assertEqual(len(set(pairs)),120)
        self.assertEqual({x for x,y in pairs},set(range(0,78,7)))
        self.assertEqual({y-x for x,y in pairs},set(range(0,100,11)))
        self.assertEqual(a.schedule(16,False),[(0,j)for j in range(16)])

    def test_censored_times(self):
        result=a.counts([[300,None],[None,1000],[200,900],[450,450],[None,None]])
        self.assertEqual(result,dict(pairs=5,before=3,after=3,earlier=1,later=2,same=1,neither=1,
                                    capped_delta_frames=1400))

    def test_check_unchanged_data(self):
        original=a.samples(a.ROOT,6,"before")[0]
        self.assertEqual(a.pair(original,original),[795,795])
        for pos in (0x100,0x500,0x502,0x504,0x50a+20*a.SIZE):
            with self.subTest(pos=pos):
                new=bytearray(original)
                new[pos]^=1
                with self.assertRaises(ValueError):
                    a.pair(original,new)

    def test_full_comparison(self):
        groups=e.verify(e.ROOT)
        baseline,extended,split=groups.values()
        self.assertEqual(a.counts([pair for cases in baseline.values()for pair in cases]),
                         dict(pairs=128,before=96,after=103,earlier=50,later=36,same=25,neither=17,
                              capped_delta_frames=-8968))
        self.assertEqual([a.counts(extended[i])["after"]for i in (3,4)],[79,70])
        for cases in (extended,split):
            for pairs in cases.values():
                result=a.counts(pairs)
                self.assertEqual(result["pairs"],120)
                self.assertTrue(result["earlier"] and result["later"])
