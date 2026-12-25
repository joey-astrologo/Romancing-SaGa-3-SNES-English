"""Confirmation only, after the two age pages."""
import unittest
from tools import sycamore_portrait as t


class Guard(unittest.TestCase):
    def test_rejects_wrong_version(self):
        with self.assertRaisesRegex(ValueError,'ages'):
            t.edits(b'')


@unittest.skipUnless(t.age.funds.CART.exists(),'Requires Sycamore guard')
class Portrait(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.cart()
        cls.image=t.apply(cls.base)

    def test_spans(self):
        self.assertEqual([(x,len(b)) for x,b in t.edits(self.base)],[
            (0x52a12,5),(0x596fb,6),(0x59754,6),(0x5c3100,308),(0x5c3300,35),(0x5c3340,53),(0x5c3400,1088)])
        self.assertEqual(self.image[0x5d07a:0x5d209],self.base[0x5d07a:0x5d209])
        self.assertEqual(self.image[0x5f0000:0x5ffa00],self.base[0x5f0000:0x5ffa00])
        self.assertEqual(t.r.sha(self.image),t.SHA)

    def test_prompt(self):
        packet=t.prompt(self.base)
        self.assertEqual(packet,self.image[0x5c3400:0x5c3840])
        self.assertEqual(packet[576:704],bytes(128))
        self.assertTrue(any(packet[:576]) and any(packet[768:]))

    @unittest.skipUnless((t.ROOT/'trial/abc/core.json').exists(),'Requires paired confirmations')
    def test_recordings(self):
        report=t.verify(t.ROOT,self.base,self.image)
        self.assertEqual(report['hp_lp'],[(n,10) for n in (75,75,150,175,55,100,50,145,145,55,90)])
        self.assertEqual((report['shots'],report['snapshots'],report['transition']),(63,45,26))
