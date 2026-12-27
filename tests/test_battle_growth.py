import unittest
from tools import honeysuckle as t


class Growth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=t.m.trial()

    def test_labels(self):
        self.assertEqual(t.r.sha(self.cart),t.SHA)
        self.assertEqual(t.m.audit(self.cart),dict(ordinary=220,ward=36,distinct=242))
        self.assertEqual(t.g.labels()[1],'WP Increased!')

    def test_recordings(self):
        self.assertEqual(len(t.g.verify(self.cart)),20)
        self.assertEqual(t.m.verify(self.cart),12)

    def test_bad_award(self):
        data=bytearray(self.cart)
        data[0x572400]^=1
        with self.assertRaises(ValueError):
            t.m.audit(bytes(data))

    def test_rejected_roll_change(self):
        path=t.g.ROOT/'50791abf'/'1'/'end.bin'
        if path.exists():
            self.assertNotEqual(path.read_bytes(),(t.g.ROOT/t.SHA[:8]/'1'/'end.bin').read_bytes())
