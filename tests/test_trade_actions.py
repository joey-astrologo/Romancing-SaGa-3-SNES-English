import unittest
from tools import asphodel as a


class TradeActions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.actions.trial()
        cls.rows=a.actions.sentences(cls.cart)

    def test_build(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        self.assertEqual(len(a.tests.inventory(self.cart)),817)

    def test_aliases(self):
        self.assertEqual(self.rows[8][1],[8,14])
        self.assertEqual(self.rows[53][1],[29,40])
        self.assertEqual(self.rows[59][1],[61,81])
        self.assertEqual(self.rows[84][1],[89,90])
        self.assertNotIn(79,[i for _,ids in self.rows.values() for i in ids])
        self.assertNotEqual(self.rows[28],self.rows[69])
        self.assertEqual(a.tests.limits(self.cart),398)

    def test_owners(self):
        extra=a.actions.trade_owners.extra(self.cart)
        self.assertEqual(set(extra)&set(self.cart[0x2f2900:0x2f2a40:16]),{216,243,248,249})
        self.assertEqual(extra[249][1],'Huang Products')
        self.assertEqual(extra[239][1],'Huang Fabrics')

    def test_replays(self):
        proof=a.tests.verify(self.cart)
        self.assertEqual(proof['samples'],dict(capital=13,smile=12))
        self.assertEqual(proof['displays'],68)

    def test_damage(self):
        for addr in (0x6c5820+498,0x6c6240+208,0x6c2702,0x44c09,0x2f1ed0):
            bad=bytearray(self.cart)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                a.tests.verify(bytes(bad))

    def test_bid(self):
        before=a.r.read_trace(a.tests.before('capital'))
        after=a.r.read_trace(a.actions.folder(self.cart,'capital'))
        wrong=[(i,k,v.replace('00161059','00161058')) for i,k,v in after]
        with self.assertRaises(ValueError):
            a.tests.compare(before,wrong,'capital')
