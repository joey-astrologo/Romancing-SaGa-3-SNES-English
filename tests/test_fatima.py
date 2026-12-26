import unittest
from tools import fatima as f


class FatimaRegression(unittest.TestCase):
    def test_failed_relocation(self):
        self.assertEqual(f.compare(),(f.ROOT/'index.html').read_text())

    def test_reservations(self):
        b = bytearray(f.parent())
        b[f.MASK] = 1
        with self.assertRaisesRegex(ValueError,'glyph map'):
            f.guard(b)
