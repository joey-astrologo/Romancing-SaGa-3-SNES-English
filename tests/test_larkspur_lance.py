"""Test Khalid's offer when he speaks with Sarah before recruiting Ellen."""
import unittest
import re
from tools import larkspur_lance_check as c

s,u=c.s,c.u


class LanceOffer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_image_and_gaps(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x485:(0x75ba40,0x75bb56),0x486:(0x75bb57,0x75bcdc)})
        self.assertEqual([(x,len(raw))for x,raw in self.info['edits'][-2:]],[(0x75ba40,669),(0x71b458,84)])
        self.assertEqual(len(s.PAGES),9)
        for k,(lo,end)in self.info['events'].items():
            self.assertEqual(s.f.event_direct.SLOT.unpack_from(self.trial,s.f.slot(k)),(lo&65535,0x75,end&65535))
            self.assertEqual(self.trial[end],0)
        for lo,end in ((0x3b2d4e,0x3b2ffb),(0x750000,s.FIRST),(0x75bcdd,0x760000)):
            self.assertEqual(self.trial[lo:end],self.base[lo:end])

    def test_guard(self):
        for pos in (0x382df3,0x3b2d4e,0x3b2f56,0x3b2f76,0x3b2f7b,0x3b2ffa,0x3d1dc0+140):
            modified=bytearray(self.base)
            modified[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                s.source(modified)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_buttons(self):
        for route in u.ROUTES:
            a,b=[u.inputs(route,side)[0]for side in (False,True)]
            self.assertEqual([i for i,(x,y)in enumerate(zip(a,b))if x!=y],
                             [78445,78446,78447]if route=='accept'else [])
        self.assertEqual(u.inputs('cancel',True)[0][77695:77698],bytes(3))
        self.assertEqual(self.trial[0x75bb20:0x75bb26],self.base[0x3b2f76:0x3b2f7c])
        self.assertEqual(self.trial[0x75bcdc-25:0x75bcdc],self.base[0x3b2fe2:0x3b2ffb])

    def test_artwork_and_gameplay(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=1319,pairs=15,frames=19590,panels=90,marks=121))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(c.ROOT/'index.html').read_text())
        shots=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(shots),34)
        self.assertTrue(all((c.ROOT/shot).is_file()for shot in shots))
