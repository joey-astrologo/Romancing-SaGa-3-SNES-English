import unittest
from tools import myrtle as m


class StrategyAwards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=m.strategy.trial()

    def test_sources_and_selection(self):
        self.assertEqual(self.cart,m.read())
        stock=m.r.rom_bytes()
        for a,z in [(0x34518,0x34720),(0x2fd539,0x2fd56c),(0x3dc000,0x3dd929),
                    (0x3d52c0,0x3d58c0),(0x30c9d,0x30cbf)]:
            self.assertEqual(self.cart[a:z],stock[a:z])
        pools=m.learn.pools(self.cart)
        self.assertEqual([len(v)for v in pools.values()],[11,3,11,5,5,5])
        self.assertEqual(len(m.learn.samples('matrix')),40)
        self.assertEqual(m.learn.names(self.cart)[26],'All Guard+')
        self.assertEqual(m.learn.names(self.cart)[105],'Last Ditch')

    def test_captain_scratch(self):
        raw=bytes.fromhex
        self.assertEqual(self.cart[0x6624d8],0x5c)
        dest=int.from_bytes(self.cart[0x6624d9:0x6624dc],'little')
        self.assertEqual(self.cart[dest:dest+7],raw('6409 ab 5c00c369'))
        for i,name in [(60,'Iiiii'),(62,'WHIJKLA')]:
            self.assertEqual(m.t.m.CASES[i][-1],name)
            shots=m.t.m.ROOT/m.SHA[:8]/'matrix'
            rows=(shots/'trace.tsv').read_text().splitlines()
            start=m.t.m.START+i*m.t.m.STEP-2
            cells=[row.split()for row in rows[start:start+m.t.m.STEP]if row.split()[1].endswith('f37e')]
            self.assertEqual([row[1]for row in cells],[f'{j+1:02x}f37e'for j in range(len(name))])
            self.assertTrue(all(row[5].startswith('00')for row in cells))

    def test_regression(self):
        evidence=m.verify(self.cart)
        self.assertEqual(evidence['art'],146)
        self.assertEqual(sum(evidence['samples'].values()),13120)
        self.assertEqual(sum(evidence['previous'].values()),26574)
