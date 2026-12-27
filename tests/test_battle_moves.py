import unittest
from tools import battle_moves as m


class Moves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=m.trial()

    def test_tables(self):
        data=m.audit(self.image)
        self.assertEqual((data['slots'],data['distinct']),(576,387))
        names=m.records(self.image)
        self.assertEqual(names[0x36e8][1:3],('Corpse Moss','Steam 242'))
        self.assertEqual(names[0x3b34][1],'Triple Hit')
        self.assertEqual(names[0x3a44][1],'Disenchant')
        self.assertEqual(names[0x2b26][1],"Hunter's Fury")

    def test_combat(self):
        self.assertEqual(m.verify_panels(self.image),18)
        self.assertEqual(m.verify_panels(self.image,True),5)
        self.assertEqual(m.combat(self.image)['ticks'],4)

    def test_guards(self):
        for pc in (0x3d31c0,0x4ec800):
            bad=bytearray(self.image)
            bad[pc]^=1
            with self.assertRaises(ValueError):
                m.audit(bytes(bad))
        with self.assertRaisesRegex(ValueError,'Wide action'):
            m.tiles('W'*25)
