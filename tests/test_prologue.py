import unittest
from unittest.mock import patch
from tools import oxalis as a


class Prologue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.prologue.trial()

    def test_parent(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        before=a.base.read()
        for lo,hi in [(0x3c093d,0x3c0bd7),(0x596c00,0x596e00),(0x59b100,0x5a0000),
                      (0x3f3aa6,0x3f3aff),(0x3f3400,0x3f39e9)]:
            self.assertEqual(before[lo:hi],self.cart[lo:hi])

    def test_full_and_skip(self):
        self.assertEqual(a.tests.verify(self.cart)['white_pixels'],[5667,6589,8508,7337])

    def test_guard(self):
        for pos in (0x3c093d,0x410000+0x805*5,0x3f39e9,0x597588):
            bad=bytearray(self.cart)
            bad[pos]^=1
            with self.assertRaises(ValueError):
                a.tests.directory(bytes(bad))
        with patch.object(a.prologue,'PAGES',[s.replace('Sinistrals','Lords') for s in a.prologue.PAGES]):
            with self.assertRaises(ValueError):
                a.prologue.sources(self.cart)

    def test_pixel_damage(self):
        path=a.prologue.folder(self.cart)/'805.bin'
        data=bytearray(path.read_bytes())
        data[64:66]=b'\xff\xff'
        with self.assertRaises(ValueError):
            a.tests.overlay(data)
        with self.assertRaises(ValueError):
            a.prologue.points('W'*32)
