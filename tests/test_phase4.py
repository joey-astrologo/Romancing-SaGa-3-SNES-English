import unittest
from tools import phase4


class PhaseFour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart = phase4.starflower.read()

    def test_combined_cartridge(self):
        result = phase4.rebuild(self.cart)
        self.assertEqual(result['available'],{'4D':14880,'4F':42896,'75':21224,'73':35136})

    def test_attract_mode(self):
        self.assertEqual(phase4.title(self.cart)['foreground'],28101)

    def test_business_redraws(self):
        self.assertEqual(phase4.trade(self.cart),dict(entries=817,states=44,graphics=50))

    def test_draw_and_travel(self):
        self.assertEqual(phase4.games(self.cart),dict(teams=16,travel=1255,stops=64))
