"""Larch's equipped ability cost display."""
from struct import unpack
import unittest
from tools import larch_costs as costs


class CostCells(unittest.TestCase):
    def test_packets(self):
        for value in range(20):
            with self.subTest(cost=value):
                packet,cell=costs.mapped(value)
                a,b,c,d=unpack('<4H',cell)
                self.assertEqual(unpack('<4H',packet),(a,c,b,d))
                self.assertEqual((a,c),(0x2362,0x2364) if value>=10 else (0x2000,0x2000))
                ids=tuple(range(0x366,0x376,4))+tuple(range(0x3e8,0x400,4))
                self.assertEqual(b,0x2000+ids[value%10])
                self.assertEqual(d,b+2)

    def test_non_numbers(self):
        for value in (-1,20,22,144,255):
            with self.assertRaises(ValueError):
                costs.mapped(value)


@unittest.skipUnless(costs.CART.exists(),'Requires the Larch full cartridge')
class PrivateCosts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=costs.CART.read_bytes()

    def test_stock_lookups(self):
        table=costs.entries(self.base)
        self.assertEqual(sum(table),221)
        self.assertEqual(costs.r.sha(table),'d6b8ef969354dc8d1430fd689cf79864f49f3ef1ead1b5c5799fb54c15b86acc')
        self.assertEqual(list(costs._fields(self.base,[148,149,39,170,29,26,176,255])),
                         [(4,12),(5,10),(6,18)])

    def test_limited_edits(self):
        image=costs.apply(self.base)
        self.assertEqual(costs.r.sha(image),costs.SHA)
        self.assertEqual([(p,len(data)) for p,data in costs.edits(self.base)],
                         [(0x5472f,6),(0x548cc,5),(0x5f4af,4),(0x5dfc00,321),(0x5dfe00,256)])
        for start,end in ((0x3e3800,0x3e39a6),(0x3e0f0d,0x3e1d0d),(0x5db6c0,0x5dbb80),
                          (0x5cba8,0x5cc4e),(0x456300,0x456400)):
            self.assertEqual(image[start:end],self.base[start:end])
        with self.assertRaises(ValueError):
            costs.apply(image)

    @unittest.skipUnless((costs.ROOT/'costs/forget/sha256.txt').exists(),'Requires paired Mesen recordings')
    def test_live_pages(self):
        report=costs.verify(costs.ROOT,self.base,costs.apply(self.base))
        self.assertEqual([v['frames'] for v in report.values()],[252,171,1481])
        self.assertEqual([report[k]['fields'] for k in ('skills','spells')],[38,7])
        self.assertEqual(sum(len(v['transfers']) for v in report.values()),16)
