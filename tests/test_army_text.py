import unittest
from tools import army_text as m


class ArmyMessages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=m.base.read()
        cls.rows=m.roster(cls.cart)

    def test_records(self):
        self.assertEqual(set(self.rows),set(range(255)))
        self.assertEqual(self.rows[235]['pc'],0x3dd795)
        self.assertEqual(self.rows[254]['pc'],0x3dd91d)
        self.assertEqual(sum(r['controls'] for r in self.rows.values()),43)
        self.assertEqual(self.rows[36]['group'],'Control only')
        self.assertIn('$41',self.rows[36]['source'])

    def test_translations(self):
        self.assertEqual(len(m.LOCAL),25)
        self.assertIn('$3c$01',self.rows[79]['target'])
        self.assertIn('$3c$00',self.rows[79]['ja'])
        for i,row in self.rows.items():
            if row['group']!='Numbered placeholder':
                self.assertNotRegex(row['target'],'[ぁ-鿿]')
            if i not in m.LOCAL:
                self.assertEqual(row['target'],row['en'])

    def test_layout(self):
        ready=m.direct(self.cart,self.rows)
        self.assertEqual(len(ready),62)
        addresses=set()
        for i,groups in ready.items():
            self.assertTrue(groups)
            for label,positions,width in groups:
                self.assertGreaterEqual(14*len(positions),width)
                self.assertFalse(addresses.intersection(positions))
                addresses.update(positions)
        self.assertNotIn(13,ready)
        self.assertNotIn(235,ready)
        self.assertEqual(ready[38][0][0],'Fire volley 1!')

    def test_invalid(self):
        damaged=bytearray(self.cart)
        damaged[m.START+4]^=1
        with self.assertRaises(ValueError):
            list(m.directory(damaged))
        for cell in (b'\x23',b'\x3c',b'\x46\x47'):
            with self.assertRaises(ValueError):
                list(m.commands(cell))
