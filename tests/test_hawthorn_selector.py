"""Command selection, shared guard bytes and full item return recordings."""
import unittest
from tools import hawthorn_selector as t


class Guards(unittest.TestCase):
    def test_wrong_parent(self):
        with self.assertRaises(ValueError):
            t.edits(b'')


@unittest.skipUnless(t.CART.exists(),'Requires Hawthorn')
class Selector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=t.CART.read_bytes()
        cls.image=t.apply(cls.parent)

    def test_source(self):
        self.assertEqual(t.h.r.sha(self.image),t.SHA)
        self.assertEqual([(pc,len(raw)) for pc,raw in t.edits(self.parent)],[(0x5dfb42,57)])
        self.assertEqual(self.image[0x5dfb4c:0x5dfb7b],self.parent[0x5dfb4b:0x5dfb7a])
        self.assertEqual(self.image[0x5dfb42:0x5dfb4c],bytes.fromhex('a5d6 c903 8900 c220 b02b'))
        self.assertEqual(self.image[0x5dfb4c+0x2b:0x5dfb7b],bytes.fromhex('7afa1860'))
        self.assertEqual(self.image[0x5dfb7b:0x5dfb90],self.parent[0x5dfb7b:0x5dfb90])
        self.assertEqual(self.image[0x50000:0x60000],self.parent[0x50000:0x60000])
        with self.assertRaises(ValueError):
            t.edits(self.image)

    def test_selector(self):
        # Read direct byte, compare immediate, BIT #0 leaves carry unchanged,
        # REP #$20 widens the accumulator before BCS.
        test=self.image[0x5dfb45]
        rep=self.image[0x5dfb49]
        for pair in range(65536):
            old=((pair&255)>=3)
            carry=(pair&255)>=test
            branch=bool((int(carry)&~rep)&1)
            self.assertEqual(branch,old)

    def test_cycles(self):
        # Compare the slow bus reads and internal clocks up to and including
        # the conditional branch. The two wrappers both enter with A8.
        self.assertEqual(self.parent[0x53c02:0x53c09],bytes.fromhex('a5d72200fb5dea'))
        self.assertEqual(self.parent[0x53c72:0x53c79],bytes.fromhex('a5d72220fb5dea'))
        for taken in (False,True):
            original=(8+8+6)+4*8+3*8+(2*8+6*taken)
            corrected=3*8+2*8+2*8+(8+8+6)+(2*8+6*taken)
            self.assertEqual(corrected,original)

    @unittest.skipUnless((t.ROOT/'timed/forest/7/party.z').exists(),'Requires Snes9x item tests')
    def test_forest(self):
        rows=[t.compare(t.ROOT/'timed',i) for i in range(8)]
        self.assertEqual(sum(k['frames'] for k in rows),54517)
        self.assertEqual([k['next_delta'] for k in rows],[0,0,0,None,0,0,0,0])
        self.assertTrue(all(k['roaming'] is None and k['trial']==k['control'] for k in rows))

    @unittest.skipUnless((t.ROOT/'timed/wide/trial/sha256.txt').exists(),'Requires Mesen menu tests')
    def test_menus(self):
        data=[t.verify_menu(t.ROOT/'timed',self.image,k) for k in t.h.levels.MODES]
        self.assertEqual([sum(d[key] for d in data) for key in ('frames','states','panels','lists')],
                         [1012,7623,42,22])


if __name__=='__main__':
    unittest.main()
