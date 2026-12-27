import unittest
from tools import battle_lists as t


class Lists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=t.trial()

    def test_sources(self):
        labels=t.entries(self.cart)
        self.assertEqual(labels[0x9b1a][1],'Pincer')
        self.assertEqual(labels[0xa78][1],'Khamsin')
        self.assertEqual(t.audit(self.cart),dict(records=403,names=350,reused=251))

    def test_select_and_cancel(self):
        self.assertEqual(t.verify_panels(self.cart),18)
        cases=t.controls(self.cart)
        self.assertEqual(sum(v['frames'] for v in cases.values()),5220)
        self.assertEqual({k for k,v in cases.items() if v['clock_only']},{'defend','punch'})

    def test_reject_damage(self):
        for pc in (0x3d0280,0x3d9b1a,0x642804):
            data=bytearray(self.cart)
            data[pc]^=1
            with self.assertRaises(ValueError):
                t.audit(bytes(data))
