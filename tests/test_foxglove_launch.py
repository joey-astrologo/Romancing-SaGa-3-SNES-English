"""Check the alternate launch and island transfers from Vanguard."""
import unittest
from tools import foxglove_launch_check as q

t,u=q.t,q.u


class Launch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_guard(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        with self.assertRaisesRegex(ValueError,'Expected Vanguard'):
            t.build(self.cart)
        for off in (4005662,0x3bab52,0x3bab77):
            image=bytearray(self.base)
            image[off]^=1
            with self.assertRaises(ValueError):
                t.source(image)

    def test_destinations(self):
        self.assertEqual(set(self.info['events']),{0x611,0x612})
        self.assertEqual(t.TEXT[0x612][1],"To World's End.")
        for n,tail in t.source(self.base).items():
            start,end=self.info['events'][n]
            menu=self.info['waits'][n][1]
            self.assertEqual(self.cart[menu:end],tail)
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(n)),(start&65535,0x73,end&65535))
            for pc in range(start,end+1):
                page,byte=divmod((pc-t.bank.FIRST)//8,2048)
                self.assertEqual(bool(self.cart[t.bank.TABLES[page]+byte]&(1<<(pc%8))),pc in self.info['marks'])
        src=t.f.slot(0x60f)
        self.assertEqual(self.base[src:src+5],self.cart[src:src+5])

    def test_paths(self):
        self.assertEqual(q.verify(),dict(pairs=11,ticks=46642,panels=27,marks=24,records=6,scripts=2))
        self.assertEqual((q.ROOT/'index.html').read_text(),q.gallery())

    def test_displays(self):
        self.assertEqual(q.probes(),dict(selectors=3072,probes=147912,hits=3198,prior=7069))
