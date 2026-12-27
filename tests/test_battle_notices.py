import unittest
from tools import nasturtium as t


class Notices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=t.loot.trial()

    def test_source(self):
        self.assertEqual(t.r.sha(self.cart),t.SHA)
        self.assertEqual(t.calls.audit(self.cart),dict(sources=306,names=266,cells=list(range(4,13))))
        self.assertEqual(t.loot.audit(self.cart),dict(slots=256,unique=244,tiles=1168,messages=512))

    def test_mesen(self):
        gaps=t.calls.verify(self.cart)
        self.assertEqual(len(gaps),17)
        for i in (0x2f5e,0x2eb4):
            self.assertEqual(gaps[i],[40,40])
        self.assertEqual(t.loot.verify(self.cart),dict(pairs=13,clock_only=[256,297]))

    def test_damage(self):
        for pos,check in ((0x524682,t.calls.audit),(0x52d508,t.calls.audit),
                          (0x638200,t.loot.audit),(0x3d0a78,t.loot.audit)):
            bad=bytearray(self.cart)
            bad[pos]^=1
            with self.assertRaises(ValueError):
                check(bytes(bad))
