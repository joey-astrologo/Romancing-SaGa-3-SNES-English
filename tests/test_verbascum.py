import unittest
from tools import verbascum_check as v


class Verbascum(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(v.verify(),dict(pairs=31,frames=78078,panels=53,marks=90))

    def test_first_tap(self):
        self.assertEqual(v.boundaries(),[27855,27858,27855,27856])

    def test_source_and_tails(self):
        cart=v.t.parent.read()
        info=v.t.event(cart)
        patch=v.t.build(cart)
        for i,tail in v.t.source(cart).items():
            n=v.t.EVENTS[i]
            lo,end=info['events'][n]
            self.assertEqual(patch[info['waits'][i][1]:end],tail)
            self.assertTrue(lo<info['waits'][i][0]<end)
        self.assertEqual(len(set(info['marks'])),90)
        with self.assertRaises(ValueError):
            v.t.event(patch)
        with self.assertRaises(ValueError):
            v.verify(control=patch,image=patch)

    def test_gallery(self):
        self.assertEqual(v.gallery(),(v.ROOT/'index.html').read_text())
        self.assertEqual(v.gallery().count('<img '),64)
