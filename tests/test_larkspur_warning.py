import unittest
from tools import larkspur_warning_check as q

s,u=q.s,q.u


class StairWarning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()
        cls.info=s.event(cls.base)
        cls.cart=s.build(cls.base)

    def test_warnings(self):
        self.assertEqual(s.r.sha(self.cart),s.SHA)
        self.assertEqual(self.info['events'],{0x4bc:(0x733778,0x7337c8),0x4bd:(0x7337c9,0x7337ed)})
        self.assertEqual(len(self.info['marks']),21)
        self.assertEqual(s.LINES,(48441,48452))
        self.assertEqual(self.base[0x420000:0x720000],self.cart[0x420000:0x720000])
        self.assertEqual(self.base[0x3b4386:0x3b462d],self.cart[0x3b4386:0x3b462d])
        for n,(a,z)in self.info['events'].items():
            self.assertEqual(self.cart[self.info['waits'][s.STEAM[n],0]:z],s.TAIL)

    def test_wrong_control(self):
        for pc in (s.f.slot(0x4bc),s.f.slot(0x4bd),0x3b4387,0x3b4401,0x3b4414):
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.assertRaises(ValueError):
                s.source(bad)
        with self.assertRaises(ValueError):
            s.event(self.cart)

    def test_solo_returns(self):
        self.assertEqual(q.verify(),dict(probes=147912,hits=1799,legacy=7069,selectors=3072,frames=6762,panels=4,visits=4))
        self.assertEqual(q.joined(s.FINAL/'trial',self.cart,s.SHA),dict(visits=2,frames=3381,screens=4))

    def test_gallery(self):
        self.assertEqual(q.gallery(),(s.FINAL/'index.html').read_text())
