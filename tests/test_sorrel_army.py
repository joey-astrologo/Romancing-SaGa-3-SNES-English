"""Chervil with strategy awards for typed and default names."""
import json
import unittest
from tools import sorrel_army as a


class SorrelArmy(unittest.TestCase):
    def test_campaign(self):
        proof=a.verify(a.ROOT,a.build())
        self.assertEqual(proof,json.loads((a.ROOT/'results.json').read_text()))
        self.assertEqual(proof['pictures'],88)
        self.assertEqual(proof['samples'],8430)
        self.assertEqual(proof['sha256'],a.SHA)

    def test_wrong_rom(self):
        with self.assertRaisesRegex(ValueError,'Wrong comparison image'):
            a.verify(a.ROOT,a.c.read())

    def test_occupied_space(self):
        changed=bytearray(a.c.read())
        changed[0x6b1400]^=1
        with self.assertRaisesRegex(ValueError,'Collision at 6b1400'):
            a.apply(bytes(changed))
