import unittest
from tools import battle_targets as t


class BattleTargets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=t.trial()

    def test_names_and_borders(self):
        data=t.audit(self.cart)
        self.assertEqual((data['slots'],data['distinct']),(320,274))
        self.assertEqual(data['placeholders'][186],'Foe BA')
        self.assertEqual(t.names(self.cart)[301],'Buné')

    def test_mesen(self):
        for key in ('upper','lower'):
            self.assertEqual(t.panel(self.cart,key),23)
        report=t.combat(t.r.sha(self.cart))
        self.assertEqual(report['states'],10)
        self.assertLessEqual(max(map(abs,report['vs_original'])),4)

    def test_guards(self):
        bad=bytearray(self.cart)
        bad[0x3d0a80]^=1
        with self.assertRaisesRegex(ValueError,'Enemy record'):
            t.names(bytes(bad))
        bad=bytearray(self.cart)
        bad[0x761402]^=1
        with self.assertRaisesRegex(ValueError,'Bad target'):
            t.audit(bytes(bad))
        with self.assertRaisesRegex(ValueError,'overflow'):
            t.mask('W'*32)
