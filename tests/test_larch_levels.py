"""Regression checks for the Skills selector and the private queue correction."""
import unittest
from tools import larch_levels as levels


class Routes(unittest.TestCase):
    def test_schools(self):
        self.assertEqual({i for pair in levels.SCHOOLS for i in pair},set(range(6)))
        self.assertEqual(levels.SCHOOLS[0],(3,))
        self.assertEqual(levels.SCHOOLS[0],levels.SCHOOLS[-1])

    def test_samples(self):
        self.assertEqual([len(levels._frames(k)) for k in levels.MODES],[240,386,386])
        for mode in levels.MODES:
            seen=set(levels._frames(mode))
            for page in levels.PAGES[mode]:
                self.assertTrue(set(range(page,page+20))<=seen)
                self.assertTrue(set(range(page+270,page+287))<=seen)


@unittest.skipUnless(levels.costs.CART.exists(),'Requires Larch full cartridge')
class LarchLevels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=levels.original()
        cls.image=levels.apply(cls.base)

    def test_edits(self):
        self.assertEqual(levels.r.sha(self.image),levels.SHA)
        self.assertEqual([(hex(k),len(v)) for k,v in levels.edits(self.base)],
                         [('0x5537b',6),('0x553b4',3),('0x5dfb46',5),('0x5dff00',27)])
        self.assertEqual(self.image[0x5530e:0x55314],bytes(levels.costs.wind_dart.SCHOOLS))
        self.assertEqual(self.image[0x5dfb4b:0x5dfb8f],self.base[0x5dfb4b:0x5dfb8f])
        with self.assertRaises(ValueError):
            levels.edits(self.image)

    def test_reader(self):
        for source,expected in ((self.base,'629ccf21dea74760d263cef14678e03ae27404446e58ab087ca16481ec20eeff'),
                                (self.image,'428bbb5540e1ec52e4cee959c7459f7fcc2474779e4b68fcd27395256fb20386')):
            repaired=levels.reader(source)
            self.assertEqual(levels.r.sha(repaired),expected)
            self.assertEqual(repaired[0x5f4af:0x5f4b3],bytes.fromhex('22006345'))
            self.assertEqual(repaired[0x456300:0x45630a],source[0x456300:0x45630a])
            self.assertEqual(repaired[0x45630a:0x45630e],bytes.fromhex('5cbafc5d'))
            self.assertEqual(repaired[0x5dfcba:0x5dfcd2],source[0x5dfcba:0x5dfcd2])
            with self.assertRaises(ValueError):
                levels.reader(repaired)
        bad=bytearray(self.base)
        bad[0x456308]^=1
        with self.assertRaises(ValueError):
            levels.reader(bad)

    @unittest.skipUnless((levels.ROOT/'wide/trial/sha256.txt').exists(),'Requires Mesen captures')
    def test_levels(self):
        report=levels.verify(levels.ROOT,self.base,self.image)
        expect={'states':7623,'selectors':14,'lists':22,'panels':42,'frames':1012,'starters':16,
                'late_removed':14}
        self.assertEqual({k:sum(v[k] for v in report.values()) for k in expect},expect)

    @unittest.skipUnless((levels.ROOT/'army/levels-slow/core.json').exists(),'Requires paired Snes9x checks')
    def test_army(self):
        report=levels.army(levels.ROOT/'army')
        for name in ('pulse','levels'):
            self.assertEqual(report[name],dict(trace=49130,memory=19700,screens=20))
        for name in ('slow','levels-slow'):
            self.assertEqual(report[name],dict(trace=21400,memory=0,screens=6))

    @unittest.skipUnless((levels.ROOT/'joined/wide/trial/sha256.txt').exists(),'Requires corrected menu checks')
    def test_joined(self):
        a,b=levels.joined()
        trial=levels.ROOT/'joined'
        report=levels.verify(trial,a,b)
        for mode in levels.MODES:
            self.assertEqual(levels.compare_repair(levels.ROOT,trial,mode),report[mode]['frames'])
