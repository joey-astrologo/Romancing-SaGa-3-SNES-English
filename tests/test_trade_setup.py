import unittest
from collections import Counter
from tools import mimosa as a


class TradeSetup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.setup.trial()

    def test_inventory(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        rows=a.tests.inventory(self.cart)
        self.assertEqual(Counter(row[0]for row in rows),dict(Message=536,Company=255,Town=26))
        counts=Counter(s for k,_,_,_,s in rows if k=='Message')
        self.assertEqual([counts[k]for k in ('Superseded','Empty','Native icon','SFC placeholder','Company suffix')],[8,18,1,19,13])
        self.assertIn((354,'{ART_NAME} accepted a shady deal!','system 1051'),[(i,en,s)for k,i,_,en,s in rows if k=='Message'])

    def test_replays(self):
        proof=a.tests.verify(self.cart)
        self.assertEqual(proof['samples'],dict(name=12,wide=9,cycle=22,cancel=5,raid=32))
        self.assertEqual(proof['panels'],108)

    def test_damage(self):
        for pos in (0x6c1be6,0x6c9880,0x6c98a0,0x6c9900,0x6c6240+2*354,0x6c6240+2*70):
            bad=bytearray(self.cart)
            bad[pos]^=1
            with self.assertRaises(ValueError):
                a.tests.inventory(bytes(bad))
        for pos in (0x47352,0x2d56c1,0x2d5761):
            bad=bytearray(self.cart)
            bad[pos]^=1
            with self.assertRaises(ValueError):
                a.tests.limits(bytes(bad))

    def test_state(self):
        for mode,key in [('name','board'),('cycle','suffix'),('wide','assistant'),('cancel','cancelled'),('raid','warning')]:
            left,right=[a.r.read_trace(a.setup.folder(c,mode))for c in (a.base.read(),self.cart)]
            for tag in (key,'state'):
                bad=[(i,k,'9 '+s if k==tag else s)for i,k,s in right]
                with self.assertRaises(ValueError):
                    a.tests.compare(left,bad,mode)
