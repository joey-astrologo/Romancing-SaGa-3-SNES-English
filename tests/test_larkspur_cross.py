"""Two departure routes and both replies to the sisters at the Loanne pub."""
import re
import unittest
from tools import larkspur_cross_check as c

s,u=c.s,c.u


class TravelPlans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_script_and_bitmap(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x46a:(0x755870,0x755a56),0x473:(0x7560c0,0x7563bf),
                                              0x47f:(0x755d78,0x755ea6),0x480:(0x755ea7,0x755fa4)})
        self.assertEqual([(x,len(raw))for x,raw in self.info['edits']if x>=0x740000],
                         [(0x755870,487),(0x74b75e,61),(0x755d78,557),(0x74b7ff,70),(0x7560c0,768),(0x74b868,96)])
        for k,(lo,end)in self.info['events'].items():
            self.assertEqual(s.f.event_direct.SLOT.unpack_from(self.trial,s.f.slot(k)),(lo&65535,0x75,end&65535))
            self.assertEqual(self.trial[end],0)
        self.assertEqual(set(self.info['lines'])-set(s.PAGES),{49430,49798,49830})
        self.assertEqual(len(self.info['lines']),19)
        for a,z in [(0x3b0000,0x3d0000),(0x7563c0,0x760000)]:
            self.assertEqual(self.base[a:z],self.trial[a:z])

    def test_source_guard(self):
        for addr in (0x3b2405,0x3b2797,0x3b2b48,0x3b2be7,0x3cd9cd,0x3cd9de):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(addr=addr),self.assertRaises(ValueError):
                s.source(changed)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_controls(self):
        self.assertEqual(u.plan('cancel')[2][115960:115963],bytes(3))
        self.assertEqual(len(c.pages('thomas')),10)
        self.assertEqual(len(list(u.cases(only_natural=True))),5)
        self.assertEqual(self.trial[0x755e73:0x755e79],self.base[0x3b2b6b:0x3b2b71])
        for k,tail in s.POST.items():
            after=self.info['events'][k][1]
            self.assertEqual(self.trial[after-len(tail)//2:after],s.h(tail))

    def test_panels(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=3242,
                                        pairs=21,frames=30826,panels=140,marks=333))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(c.ROOT/'index.html').read_text())
        shots=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(shots),72)
        self.assertTrue(all((c.ROOT/shot).is_file()for shot in shots))
