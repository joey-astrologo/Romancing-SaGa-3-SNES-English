"""Guard the army changes and check the complete post-battle route."""
import unittest

from tools import pine as p


class Pine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.base(p.join.elm.ROM.read_bytes())
        cls.image=p.build(cls.base)
        cls.report=p.check_story(p.ROOT,cls.image)

    def test_army_overlay(self):
        self.assertEqual(p.r.sha(self.image),p.SHA)
        self.assertEqual(self.report['routing'],dict(slots=3072,samples=229379,added=77,earlier=1068))
        self.assertEqual(self.image[0x20000:0x30000],p.join.skills.CART.read_bytes()[0x20000:0x30000])
        self.assertEqual(self.image[0x50000:0x60000],self.base[0x50000:0x60000])
        with self.assertRaises(ValueError):
            p.build(self.image)

    def test_all_choices(self):
        routes=self.report['routes']
        self.assertEqual({key:v["event"] for key,v in routes.items()},dict(prep='AAD',battle='85B'))
        self.assertEqual({k for v in routes.values() for _,k in v['choices']},{0,1,2,3,255})
        self.assertEqual(sum(r['samples'] for r in routes.values()),55014)

    def test_roaming_after_all_items(self):
        self.assertEqual(len(self.report['forest']),8)
        self.assertEqual(sum(r['frames'] for r in self.report['forest']),54517)
        self.assertEqual(sum(r['screens'] for r in self.report['forest']),104)
        self.assertEqual(sum(r['memory'] for r in self.report['forest']),40)
