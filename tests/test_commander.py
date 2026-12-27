import unittest

from tools import camellia as build, commander


class Commander(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=commander.trial()

    def test_records(self):
        self.assertEqual(build.r.sha(self.cart),build.SHA)
        self.assertEqual(commander.audit(self.cart),dict(formations=26,strategies=7,headings=4,
                                                       skills=64,items=256,fusion=1))

    def test_bad_strategy(self):
        copy=bytearray(self.cart)
        copy[0x708540]^=1
        with self.assertRaises(ValueError):
            commander.audit(bytes(copy))

    def test_menu_controls(self):
        self.assertEqual(commander.states(self.cart),134)

    def test_ink(self):
        self.assertEqual(commander.visuals(self.cart),72)

    def test_standard_controls(self):
        self.assertEqual(commander.ordinary(self.cart),1060)
