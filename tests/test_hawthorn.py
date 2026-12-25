"""Reproduce each combined check and retain the two failing timing controls."""
import json
import unittest
from tools import hawthorn as h


class Hawthorn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=h.ROOT/'actor'
        cls.base,cls.image=h.build()
        cls.report=json.loads((cls.d/'results.json').read_text())

    def test_sources(self):
        old=(h.ROOT/'first/test.sfc').read_bytes()
        self.assertEqual(h.r.sha(old),h.EARLY)
        self.assertEqual(h.r.sha(h.first_guard(old)),h.FIRST)
        self.assertEqual(h.width_guard(old),self.image)
        self.assertEqual(self.image,(self.d/'test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'width dispatch'):
            h.width_guard(self.image)
        self.assertEqual(self.image[0x5f4af:0x5f4b3],bytes.fromhex('22006345'))

    def test_negative_replays(self):
        for name,sha,error in [('first',h.EARLY,'Earlier campaign changed'),
                               ('fixed',h.FIRST,'Unexpected battle memory differences')]:
            with self.assertRaisesRegex(ValueError,error):
                h.throne.verify_pair(h.ROOT/name/'throne',candidate=sha)

    def test_throne(self):
        v=h.throne.verify_pair(self.d/'throne',candidate=h.SHA)
        self.assertEqual(v['boss'],6684)
        self.assertEqual(v['summary'],dict(frames=29,bytes=85,adjacent=82))
        self.assertEqual(h.throne.checkpoints(self.d/'throne',v['differences']),self.report['samples'])

    def test_lists(self):
        menus=h.levels.verify(self.d/'levels',self.base,self.image)
        self.assertEqual(menus,self.report['menus'])
        self.assertEqual(sum(v['frames']for v in menus.values()),1012)

    def test_magic(self):
        v=h.spells(self.d)
        self.assertEqual((v['commands'],len(v['cases']),v['frames']),(36,45,48241))
        self.assertEqual(self.report['magic'],json.loads(json.dumps(v)))

    def test_items(self):
        self.assertEqual(h.items(self.d,self.image),self.report['items'])
        v=h.mobility(h.ROOT/'exits')
        self.assertEqual(v['counts'],self.report['exits']['counts'])
        self.assertEqual(v['counts']['pairs'],128)

    def test_routes(self):
        v=h.laurel.story(self.d,self.image,candidate=h.SHA,compare_items=h.encounters)
        self.assertEqual(v['encounters']['frames'],54517)
        self.assertEqual(v['army'],19700)
        self.assertEqual(v['joins'],64)
        self.assertEqual(v['palace']['idle'],62816)

    def test_safety(self):
        v=h.h.safety(self.d,self.image,candidate=h.SHA,throne=True)
        self.assertEqual(v['routing']['arrival_marks'],1662)
        self.assertEqual(v['saves']['reloads'],27)
