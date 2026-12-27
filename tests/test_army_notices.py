import unittest
from tools import cleome as c


class Notices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=c.t.trial()

    def test_rebuild(self):
        self.assertEqual(self.cart,c.read())
        a,b=c.t.src.START,c.t.src.END
        self.assertEqual(self.cart[a:b],c.base.read()[a:b])

    def test_operand(self):
        pages=c.t.pages
        self.assertEqual(list(pages(bytes.fromhex('2601 51 3a40 2f 24 52 3a40 2e'))),[(64,1),(64,1)])
        self.assertEqual(list(pages(bytes.fromhex('4000 51 24 52 2e'))),[(8,2)])

    def test_occupied(self):
        for pc in (0x662960,0x651100,0x714000):
            b=bytearray(c.base.read())
            b[pc]^=1
            with self.assertRaises(ValueError):
                c.t.changes(b)

    def test_ledger(self):
        proof=c.verify(self.cart)
        self.assertEqual((proof['messages'],proof['distinct'],proof['lines']),(62,54,87))
        self.assertEqual(len(proof['local']),12)
        self.assertEqual(proof['survey']+proof['direct'],17619)
        self.assertEqual(sum(proof['inherited']),15448)
