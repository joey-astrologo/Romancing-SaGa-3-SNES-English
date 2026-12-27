import unittest
from tools import heliotrope as h


class ArmyTotals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=h.m.trial()

    def test_steam_and_controls(self):
        m=h.m
        self.assertEqual(self.cart,h.read())
        self.assertEqual(self.cart[0x3dc000:0x3dd929],m.r.rom_bytes()[0x3dc000:0x3dd929])
        roster=m.a.src.roster(self.cart)
        expected={i:f'{m.HEAD} Survivors: 00 {label} 00' for i,label in m.LABELS.items()}
        expected[9]='Survivors Match / Soldiers: 00 / Soldiers: 00'
        expected[42]=f'enemies hit! {m.HEAD} trebuchet soldiers down.'
        for i,text in expected.items():
            self.assertNotIn(i,m.a.src.LOCAL)
            self.assertEqual(text,' '.join(m.a.src.TAG.sub(' ',roster[i]['target']).split()))

    def test_right_captains(self):
        self.assertEqual({i//256-16 for i in h.m.samples('allies')},{*range(8),255})
        self.assertEqual({i//256 for i in h.m.samples('teams')},{*range(1,15)})

    def test_captures(self):
        proof=h.verify(self.cart)
        self.assertEqual(sum(proof['samples'].values()),6999)
        self.assertEqual(proof['pictures'],69)
        self.assertEqual(sum(h.previous().values()),38961)
