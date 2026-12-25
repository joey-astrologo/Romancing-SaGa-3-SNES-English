import unittest
from tools import coriander_growth_guard as guard, coriander_growth_probes as probes


class GrowthGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=guard.g.parent()

    def test_addresses(self):
        for layout in 'AB':
            before=dict(guard.g.recipe(layout))
            after=dict(guard.recipe(layout))
            self.assertEqual(guard.r.sha(guard.apply(self.base,layout)),guard.CART[layout])
            self.assertEqual(sorted(after)[2:5],list(guard.ENTRY))
            for k,v in after.items():
                if k>=0x61e600:
                    self.assertEqual(v,before[k])
            for old,new in zip((0x61e310,0x61e400,0x61e500),guard.ENTRY):
                hook=guard.h('22daaafe')
                self.assertEqual(old+before[old].index(hook),new+after[new].index(hook))

    def test_guards(self):
        for pos in (0x61e2e8,0x21e2e8,0x61e3e2,0x61e509,0x3eb585,0x3ea414,0x3ec22f):
            img=bytearray(self.base)
            img[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                guard.edits(img,'B')
        with self.assertRaises(ValueError):
            guard.edits(self.base[:4096]+guard.h('e8e261')+self.base[4099:],'A')

    def test_matrix_coverage(self):
        self.assertEqual(len(set(probes.CASES)),468)
        self.assertEqual({i for k,_,_,_,i in probes.CASES if k!=1},set(range(11)))
        self.assertEqual({i for k,_,_,_,i in probes.CASES if k==1},{0,1})
        for actor in probes.ACTORS:
            self.assertEqual(sum(probes.matches(case)for case in probes.CASES if case[1]==actor),3)

    @unittest.skipUnless((probes.ROOT/'B/trial.json').exists(),'Requires local selector sweeps')
    def test_states(self):
        for layout in 'AB':
            report=probes.verify(probes.ROOT/layout,self.base,layout)
            self.assertEqual((report['cases'],report['states'],report['translated'],report['fallback'],
                              report['corrected'],report['incorrect_fallbacks']),(468,2808,18,450,204,0))
