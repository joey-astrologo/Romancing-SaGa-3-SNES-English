"""Two palace callers, the forest return and Monika’s warning."""
import re
import unittest
from tools import larkspur_monika_check as c

s,u=c.s,c.u


class MonikaOuting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_prior_ownership(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x423:(0x7587b0,0x7589e5),0x4a0:(0x7589e6,0x758b09)})
        self.assertEqual([(p,len(v))for p,v in self.info['edits']],
                         [(0x4114af,5),(0x411720,5),(0x7587b0,858),(0x71ae06,108)])
        for p,z in [(s.OLD,s.OLD_END),(s.MASK,s.MASK+len(s.BITS)),(0x757488,0x7577aa),
                    (0x3b0000,0x3c0000)]:
            self.assertEqual(self.trial[p:z],self.base[p:z])
        first=self.info['paths'][47145][0]
        self.assertEqual(self.trial[first:first+14],self.base[0x437f91:0x437f9f])
        self.assertEqual(self.info['paths'][47145],[m-s.RETAIN[0]+first for m in s.RETAIN])
        self.assertEqual(set(self.info['lines']),{51181,51186,51193,51205,51210,51213,47142,47152})

    def test_guards(self):
        for pos in (0x411720,0x4114af,s.OLD,s.MASK,s.RETAIN[0],0x3b11f0,0x3b1298,0x3b376a,0x756c74):
            changed=bytearray(self.base)
            changed[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                s.source(changed)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_confirmation(self):
        self.assertEqual(u.plan('julian',False),u.plan('julian',True))
        a,b=[u.plan('monika',en)[0]for en in (False,True)]
        self.assertEqual([n for n,(x,y)in enumerate(zip(a,b))if x!=y],[138314,138315,138316])
        self.assertEqual(b[138314:138317],bytes([255])*3)

    def test_replay(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=4552,
                                        pairs=10,frames=42935,panels=60,marks=158))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(s.FINAL/'index.html').read_text())
        links=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(links),34)
        self.assertTrue(all((s.FINAL/link).is_file()for link in links))
