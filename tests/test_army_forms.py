import unittest
from tools import gazania as g


class ArmyFormations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=g.base.read()
        cls.cart=g.f.trial()

    def test_roster(self):
        rows=g.f.names(self.parent)
        self.assertEqual((len(rows),len(set(rows.values()))),(27,22))
        self.assertEqual(sorted(set(range(1,33))-rows.keys()),[14,29,30,31,32])
        self.assertEqual(self.cart[0x3d5740:0x3d58c0],self.parent[0x3d5740:0x3d58c0])
        self.assertEqual(g.r.sha(self.cart),g.SHA)

    def test_source_drift(self):
        damaged=bytearray(self.parent)
        damaged[0x3d5800]^=1
        with self.assertRaises(ValueError):
            g.f.names(damaged)

    def test_mapping(self):
        table=self.cart[g.f.TABLE:g.f.TABLE+1536]
        addresses=[int.from_bytes(table[i:i+2],'little')for i in range(0,len(table),2)]
        self.assertEqual(sum(bool(p)for p in addresses),27*6)
        self.assertFalse(any(table[:512]))
        self.assertEqual(sum(bool(p&0x4000) for p in addresses),13*6)

    def test_records(self):
        pairs,states=g.verify(self.cart)
        self.assertEqual(len(pairs),16)
        self.assertEqual(states['awards'],10910)
        self.assertEqual(states['first']+states['matrix'],3610)
