import unittest
from tools import larkspur_shipwreck_check as q

s,u=q.s,q.u


class WashedAshore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()
        cls.info=s.event(cls.base)
        cls.cart=s.build(cls.base)

    def test_arrival(self):
        self.assertEqual(s.r.sha(self.cart),s.SHA)
        self.assertEqual(self.info['events'],{0x4c0:(0x733c00,0x733f8e),0x4c1:(0x733450,0x7334b7)})
        self.assertEqual(len(self.info['marks']),175)
        self.assertEqual(s.LINES,(48539,48542,48548,48556,48586,48644,48646))
        self.assertEqual(self.base[0x420000:0x720000],self.cart[0x420000:0x720000])
        for k,(x,y,pad)in s.OLD.items():
            a=self.info['paths'][k,0][0]
            z=self.info['waits'][k,0]
            self.assertEqual(self.cart[a:z],self.base[x:y])
        self.assertEqual(self.cart[0x733484:0x733487],s.h('2b4024'))

    def test_wrong_control(self):
        for pc in (s.f.slot(0x4c0),s.f.slot(0x4c1),0x3b44fe,0x3b45e8,0x427243):
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.assertRaises(ValueError):
                s.source(bad)
        with self.assertRaises(ValueError):
            s.event(self.cart)

    def test_arrival_proof(self):
        self.assertEqual(q.verify(),dict(probes=147912,hits=1778,legacy=7069,selectors=3072,frames=24445,panels=14,visits=2))
        self.assertEqual(q.joined(s.FINAL/'trial',self.cart,s.SHA),dict(visits=2,frames=24445,screens=18))

    def test_gallery(self):
        self.assertEqual(q.gallery(),(s.FINAL/'index.html').read_text())
