"""Coverage for the separate prisoner visit in the cave."""
import re
import unittest
from tools import larkspur_cave_check as c

s,u=c.s,c.u


class CaveEncounter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_ownership(self):
        self.assertEqual(s.r.sha(self.base),s.m.SHA)
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x4a2:(0x758fb8,0x7591b2),0x4a3:(0x7591b3,0x759343),
                                             0x4a4:(0x759344,0x759406),0x8bd:(0x7554a0,0x755543),
                                             0x4a9:(0x755544,0x75559f)})
        self.assertEqual([(p,len(v))for p,v in self.info['edits']],
                         [(0x41172a,5),(0x41172f,5),(0x411734,5),(0x758fb8,1103),(0x71af07,138),
                          (0x412bb1,5),(0x41174d,5),(0x7554a0,256),(0x74b6e4,32)])
        self.assertEqual(set(self.info['lines']),{47216,47220,47236,47244,47252,47266,47274,47280,
                                                 47285,17319,17323,17325,17327,47444})
        self.assertEqual(self.trial[0x3b0000:0x3d0000],self.base[0x3b0000:0x3d0000])
        for pos,raw in s.m.event(c.b.read())['edits']:
            self.assertEqual(self.trial[pos:pos+len(raw)],raw)
        self.assertEqual(self.trial[0x755535:0x755543],self.base[0x3c479d:0x3c47ab])

    def test_guards(self):
        for lo,hi in s.BOUNDS.values():
            for pos in (lo,hi-1):
                changed=bytearray(self.base)
                changed[pos]^=1
                with self.subTest(pos=pos),self.assertRaises(ValueError):
                    s.source(changed)
        for bad in (c.b.read(),self.trial):
            with self.assertRaises(ValueError):
                s.event(bad)

    def test_steam_advances(self):
        for route in u.ROUTES:
            old,new=(u.plan(route,en)[0]for en in (False,True))
            self.assertEqual(len(old),len(new))
            self.assertEqual([n for n,(x,y)in enumerate(zip(old,new))if x!=y],
                             []if route in ('exit','both')else [142924,142925,142926])
        self.assertEqual([s.f.batch.width(s.PAGES[n][0][0])for n in (17323,17325,17327)],[124,126,89])
        self.assertTrue(all(not u.setup(k)for k in ('exit','julian','old','new','cancel')))

    def test_proof(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=4810,
                                        pairs=7,frames=15582,panels=39,marks=258))

    def test_report(self):
        html=c.gallery()
        self.assertEqual(html,(s.FINAL/'index.html').read_text())
        links=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(links),44)
        self.assertTrue(all((s.FINAL/link).is_file()for link in links))
