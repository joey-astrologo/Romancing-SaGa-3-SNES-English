"""Regression tests for the visit to Monika's room."""
import re
import unittest
from tools import larkspur_quarters_check as c

u,s=c.u,c.s


class MonikaQuarters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_overlay(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(len(s.PAGES),8)
        self.assertEqual([(a,len(v))for a,v in self.info['edits']if a>=0x740000],
                         [(0x756a88,626),(0x74b9a1,79),(0x756f70,683),(0x74ba3e,86)])
        for n,(a,z)in self.info['events'].items():
            self.assertEqual(s.f.event_direct.SLOT.unpack_from(self.trial,s.f.slot(n)),(a&65535,0x75,z&65535))
            self.assertEqual(self.trial[z],0)
        for a,z in [(0x3b0000,0x3c0000),(0x447c95,0x447dbf),(0x75721b,0x760000)]:
            self.assertEqual(self.trial[a:z],self.base[a:z])

    def test_source(self):
        for pos in (0x3b1b34,0x3b1b35,0x3b1b7c,0x3b1ba7,0x3b1c3a,0x3b1e84,0x3b1eb8,0x3d1480+6*8):
            data=bytearray(self.base)
            data[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                s.source(data)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_inputs(self):
        for route in u.ROUTES:
            a,b=(u.plan(route,e)[0]for e in (False,True))
            t={'guard':137929,'brother':137954,'escape':138874}.get(route)
            self.assertEqual([i for i,v in enumerate(zip(a,b))if v[0]!=v[1]],list(range(t,t+3))if t else [])

    def test_gameplay(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=3746,pairs=18,
                                          frames=28246,panels=49,marks=231))

    def test_report(self):
        html=c.gallery()
        self.assertEqual(html,(s.FINAL/'index.html').read_text())
        links=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(links),38)
        self.assertTrue(all((c.ROOT/x).is_file()for x in links))
