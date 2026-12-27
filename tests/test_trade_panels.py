import unittest
from collections import Counter
from tools import calathea as a


class BusinessPanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.panels.trial()
        cls.rows=a.panels.messages(cls.cart)

    def test_build(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        self.assertEqual(self.cart[0x3d7800:0x3d9800],a.base.read()[0x3d7800:0x3d9800])
        self.assertEqual(len(a.tests.inventory(self.cart)),765)

    def test_sources(self):
        self.assertEqual(Counter(src.split()[0] for _,_,src in self.rows.values()),
            dict(goods=46,goods_help=46,trade_actions=15,trade_action_help=15,town_help=26,
                 industry_help=53,system=39,Composite=13))
        self.assertEqual(self.rows[229][1],'Claudius')
        self.assertEqual(self.rows[523][1]+' '+a.panels.TOWN,
                         'The main settlement along the Iskar River to the north.')
        self.assertFalse(set(self.rows)&{90,112,126,233,281,449})

    def test_limits(self):
        budgets={19:72,20:79,21:96,22:72,23:79,24:96,26:80,27:80,28:68,
                 29:32,30:80,31:48,32:96,35:64,36:40,37:28,38:64,39:32,
                 40:112,42:32,43:32,44:64,323:160}
        for i,n in budgets.items():
            self.assertLessEqual(a.panels.f.batch.width(self.rows[i][1])-1,n)
        for i in range(187,233):
            text=a.panels.CALL+self.rows[i][1]+self.rows[71][1]
            self.assertLessEqual(a.panels.f.batch.width(text),480)

    def test_captures(self):
        proof=a.tests.verify(self.cart)
        self.assertEqual(sum(proof['samples'].values()),77)
        self.assertEqual(sum(proof['labels'].values()),125)
        self.assertEqual(proof['companies'],203)

    def test_damage(self):
        for offset in (0x6c6240+2*523,0x3d7800+2*187):
            bad=bytearray(self.cart)
            bad[offset]^=1
            with self.assertRaises(ValueError):
                a.tests.inventory(bytes(bad))

    def test_funding_regression(self):
        for mode in ('group','capital'):
            left,right=[a.r.read_trace(a.panels.ROOT/h[:8]/('test-'+mode)) for h in (a.base.SHA,a.SHA)]
            wrong=[(i,k,v.replace('00601056','00601055').replace('00040800','00040801'))for i,k,v in right]
            with self.assertRaises(ValueError):
                a.tests.compare(mode,left,wrong)
