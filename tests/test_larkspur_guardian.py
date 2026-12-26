"""Julian in the captain's cabin and the two farewell callers."""
import unittest
from tools import larkspur_guardian_check as q

s,u=q.s,q.u


class Escort(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent.read()
        cls.cart=s.build(cls.base)
        cls.info=s.event(cls.base)

    def test_source_and_regions(self):
        self.assertEqual(s.r.sha(self.cart),s.SHA)
        self.assertEqual(self.info['events'],{0x4b4:(0x732470,0x73280c),0x427:(0x7329b0,0x732afc),
                                              0x429:(0x732afd,0x732b7e),0x4b9:(0x732b7f,0x732bf0)})
        self.assertEqual(len(self.info['marks']),199)
        self.assertEqual(set(s.LINES),{51627,51691,48167,48187,48303})
        self.assertIn(s.h('4f0c4f1d28'),self.cart[0x7329b0:0x732afc])
        self.assertEqual(self.cart[0x732470:0x732478],s.h('3380af04bf35f582'))
        self.assertEqual(self.cart[0x732b7f:0x732bad],self.base[0x3b4272:0x3b42a0])
        self.assertEqual(self.base[0x420000:0x720000],self.cart[0x420000:0x720000])
        self.assertEqual(self.base[0x730000:0x732470],self.cart[0x730000:0x732470])

    def test_occupied_rejected(self):
        for n,(a,z)in s.BOUNDS.items():
            for pc in (s.f.slot(n),0x3b0000+a,0x3b0000+z-1):
                bad=bytearray(self.base)
                bad[pc]^=1
                with self.assertRaises(ValueError):
                    s.source(bad)
        with self.assertRaises(ValueError):
            s.event(self.cart)

    def test_walk(self):
        self.assertEqual(s.r.sha((s.FINAL/'palace/field.tsv').read_bytes()),'9d2686a7a45985892407e5df6d5f9efea64d8618d5dadd3780a53a642773bc4f')
        self.assertEqual(s.r.sha(u.ROOM.read_bytes()),u.STATE)
        self.assertEqual(q.fast(),(28,8,2))
        self.assertEqual(q.verify(),dict(probes=147912,hits=1506,legacy=7069,selectors=3072,frames=33379,panels=22,visits=6))
        self.assertEqual(q.joined(s.FINAL/'trial',self.cart,s.SHA),dict(visits=6,frames=33379,screens=35))

    def test_gallery(self):
        self.assertEqual(q.gallery(),(s.FINAL/'index.html').read_text())
