"""Retain the two Marigold failures as regression cases."""
import unittest
from tools import marigold as t, marigold_trial,marigold_council as c,sundew


class HeldTrials(unittest.TestCase):
    def test_dormant_calls(self):
        self.assertEqual(t.build()[-1],t.read())
        trial=t.threats.build(t.v.read())
        self.assertEqual(t.r.sha(trial),t.threats.SHA)
        self.assertEqual(c.verify(sundew.FINAL/'outpost',sundew.read())['frames'],15700)

    def test_palace_regression(self):
        bad=marigold_trial
        self.assertEqual(bad.robin.apply(t.read()),bad.read())
        self.assertEqual((bad.FINAL/'title.sfc').read_bytes(),t.read())
        for case,count in [('third',0),('short',0),('second',863),('before',356),('after',460)]:
            def path(top):
                return top/'routes/narcissus'/case
            def fields(top):
                return [x.split() for x in (path(top)/'field.tsv').read_text().splitlines()]
            x,y=fields(bad.FINAL),fields(t.FINAL)
            self.assertEqual(len(x),len(y))
            delta=[(a,b)for a,b in zip(x,y)if a!=b]
            self.assertEqual(len(delta),count)
            self.assertTrue(all(a[:13]+a[14:]==b[:13]+b[14:]for a,b in delta))
            self.assertEqual((path(bad.FINAL)/'screens.z').read_bytes(),(path(t.FINAL)/'screens.z').read_bytes())
