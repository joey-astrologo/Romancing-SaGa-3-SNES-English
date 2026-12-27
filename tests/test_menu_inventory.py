import unittest
from unittest.mock import patch
from tools import celandine, checkpoint, menu_formation_help as forms, menu_inventory as inventory, menu_objectives as events


class Menus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=forms.base.read()

    def test_shared_descriptions(self):
        data=inventory.inventory(self.parent)
        self.assertEqual(data['by_owner'],{'Stars':5,'Items':18,'Skills and Spells':145,
                                          'Formation Y':15,'Unused':2})
        self.assertEqual(data['pages'],{1:61,2:84})
        self.assertEqual(data['items'],30)
        self.assertEqual(data['labels']['Inventory'],255)

    def test_formation(self):
        cart=forms.trial()
        self.assertEqual(forms.r.sha(cart),forms.SHA)
        stats,seen=forms.verify(cart)
        self.assertEqual(stats,dict(choices=21,states=181,party_samples=97))
        self.assertEqual(set(seen),set(forms.DELAYS))
        data=forms.rows(cart)
        self.assertEqual(data[31][1],data[0][1])
        self.assertNotEqual(data[31][1],data[10][1])

    def test_events(self):
        self.assertEqual(events.r.sha(events.trial()),events.SHA)
        self.assertEqual(events.verify(celandine.SHA),dict(states=4233,pictures=72,objectives=36,latest_scanline=163))

    def test_combined(self):
        cart=celandine.build()
        self.assertEqual(celandine.bag.verify(cart),dict(frames=2402,snapshots=42,vram=8,headers=10))
        self.assertEqual(forms.verify(cart)[0]['choices'],21)

    def test_guarded_mirrors(self):
        for module,pc in ((events,0x760800),(forms,0x704200)):
            image=bytearray(self.parent)
            image[pc]^=1
            with self.assertRaises(ValueError):
                module.changes(bytes(image))
        gaps=[(200,300),(0,40)]
        self.assertEqual(checkpoint.fit(gaps,40),0)
        with self.assertRaises(ValueError):
            checkpoint.fit(gaps,101)

    def test_events_overflow(self):
        with patch.object(events,'LABELS',('W'*99,)+events.LABELS[1:]):
            with self.assertRaisesRegex(ValueError,'overflow'):
                events.changes(self.parent)
