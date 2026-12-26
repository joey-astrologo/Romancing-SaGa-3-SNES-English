"""Loanne patrons, bartender and selector proof."""
import re
import unittest
from tools import larkspur_pub_check as c

s=c.s


class LoannePub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.cart=s.build(cls.base)

    def test_overlay(self):
        self.assertEqual(c.r.sha(self.cart),s.SHA)
        self.assertEqual(len(s.PAGES),14)
        self.assertEqual([(k,len(v))for k,v in self.info['edits'][-2:]],[(0x75af50,1027),(0x71b2fa,129)])
        self.assertEqual(set(self.info['events']),set(range(0x497,0x49c)))
        for n,(lo,end)in self.info['events'].items():
            self.assertEqual(s.f.event_direct.SLOT.unpack_from(self.cart,s.f.slot(n)),(lo&65535,0x75,end&65535))
            self.assertEqual(self.cart[end],0)
        for lo,end in [(0x3b34a9,0x3b35ff),(0x750000,0x75af50),(0x75b353,0x760000),
                       (s.p.HIGH,0x71b2fa),(0x71b37b,s.p.HIGH+4096)]:
            self.assertEqual(self.cart[lo:end],self.base[lo:end])

    def test_native_guards(self):
        for at in (0x3b34a9,0x3b34da,0x3b3521,0x3b357d,0x3b35c7,0x3d1dc0,0x382de0):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.subTest(at=at),self.assertRaises(ValueError):
                s.source(bad)
        with self.assertRaises(ValueError):
            s.build(self.cart)

    def test_unaltered_controls(self):
        menu=self.info['events'][0x49a][1]
        self.assertEqual(self.cart[menu-15:menu],self.base[0x3b35a6:0x3b35b5])
        start,end=self.info['events'][0x49b]
        self.assertEqual(self.cart[start:end].count(s.h('351682')),1)
        self.assertEqual(self.cart[self.info['paths'][50873][-3]-3:self.info['paths'][50873][-3]],s.h('351682'))
        self.assertEqual(self.cart[self.info['paths'][50822][0]-3:self.info['paths'][50822][0]],s.h('2b0824'))

    def test_recordings(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=1383,pairs=11,marks=185,
                                        frames=6587,screens=34,phases=9))
        self.assertEqual(c.joined(c.ROOT/'trial',self.cart,s.SHA),dict(routes=11,frames=6587,screens=34))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(c.ROOT/'index.html').read_text())
        links=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(links),36)
        self.assertTrue(all((c.ROOT/name).is_file()for name in links))
