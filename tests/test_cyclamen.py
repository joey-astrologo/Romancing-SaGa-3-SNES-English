import unittest
from tools import cyclamen as c


class Cyclamen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=c.digits.trial()

    def test_menu_coverage(self):
        data=c.menu_inventory.inventory(self.cart)
        self.assertEqual(data['sha256'],c.SHA)
        self.assertEqual(data['labels']['Skill names'],180)
        self.assertEqual(data['labels']['Spell names'],42)
        self.assertEqual(sum(data['by_owner'].values()),185)

    def test_live_cases(self):
        data=c.evidence(self.cart)
        self.assertEqual(sum(x['snapshots'] for x in data.values()),194)
        self.assertEqual(sum(x['states'] for x in data.values()),13763)

    def test_collision_guards(self):
        for module,addr in ((c.leonid,0x65a200),(c.digits,0x5e0120)):
            with self.assertRaises(ValueError):
                module.changes(self.cart)
