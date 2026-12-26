import unittest
from tools import hibiscus_gates as g,hibiscus_gates_check as proof


class GovernmentGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=g.s.read()
        cls.image=g.read()
        cls.info=g.event(cls.base)

    def test_active_only(self):
        self.assertEqual(g.q.yew.join(self.base,self.base,self.info['edits']),self.image)
        self.assertEqual(len(set(g.RECORDS)),21)
        self.assertEqual(len(self.info['marks']),631)
        self.assertEqual(self.info['fallback'],0x6b0967)
        self.assertEqual(set(self.info['events']),{0x915})
        self.assertEqual(set(self.info['redirected']),{0x90c,0x90d,0x959,0x95b,0x95c,0x95d,0x95e})
        for n,(pc,end,ev,target,limit,d1,d2)in self.info['rows'].items():
            slot=g.g.home.slot(n)
            self.assertEqual(self.image[slot:slot+5],bytes(5))
            at=0x3c0000+pc-1
            self.assertEqual(self.image[at:at+2],g.h('4f5c'))
            self.assertEqual(ev,n)
            self.assertEqual(self.base[at:at+2],self.image[0x4d0000+target:0x4d0002+target])
            self.assertEqual((d1,d2),(1,1)if n<0x910 else(2,3))

    def test_guard(self):
        result=proof.cpu.verify(g.ROOT/'guard',self.image,self.info)
        self.assertEqual(result,dict(probes=3667,active=12,legacy=6))
        with self.assertRaisesRegex(ValueError,'Expected Sundew'):
            g.event(self.image)

    def test_extended_fight_and_inactive_purchases(self):
        result=proof.marigold_council.verify(g.ROOT/'fight',self.image)
        self.assertEqual((result['frames'],result['restored']),(15700,142578))
        self.assertEqual(proof.purchases(g.ROOT/'development',self.image,g.SHA),
                         dict(visits=53,frames=90630,screens=318))

    def test_active_cases(self):
        result=proof.crisis(g.ROOT/'crisis',self.info,g.SHA)
        self.assertEqual((result['frames'],result['screens']),(39250,141))
        data=proof.products.visits(g.ROOT/'products',g.PARENT,g.SHA)
        self.assertEqual((len(data['visits']),data['frames'],data['screens']),(49,50210,149))
        self.assertEqual(data['shifts'],[3,29])
        self.assertEqual(data['boundary']['136570-36'],[False,False])
        self.assertEqual(data['boundary']['136572-1'],[True,False])
        self.assertEqual(data['boundary']['136601-1'],[True,True])
