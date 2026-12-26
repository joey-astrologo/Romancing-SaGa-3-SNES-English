"""Thomas’s conversation with Sarah at the Loanne pub."""
import unittest
import re
from tools import larkspur_table_check as c

u,s=c.u,c.s


class ThomasTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_sources_and_guards(self):
        self.assertEqual(c.r.sha(self.trial),s.SHA)
        self.assertEqual(len(self.info['lines']),21)
        self.assertEqual(self.info['events'],{0x484:(0x75c2a0,0x75c96f)})
        self.assertEqual(self.info['edits'][-1],(s.f.slot(0x484),s.h('a0c2756fc9')))
        self.assertEqual([(p,len(d))for p,d in self.info['edits'][:-1]],[(0x75c2a0,1744),(0x71b564,218)])
        for at in (0x382df3,0x3b2d4f,0x3b2daa,0x3b2e40,0x3b2ed2,0x3d1dc0):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.subTest(at=at),self.assertRaises(ValueError):
                s.source(bad)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_disjoint(self):
        from tools import larkspur_pub as pub
        for lo,raw in pub.event(self.base)['edits']:
            self.assertEqual(self.trial[lo:lo+len(raw)],self.base[lo:lo+len(raw)])
        for lo,end in ((0x3b2d4e,0x3b2f3b),(0x750000,s.FIRST),(0x75c970,0x760000)):
            self.assertEqual(self.trial[lo:end],self.base[lo:end])

    def test_timing(self):
        self.assertEqual([v for _,v in self.info['holds']],[8]*6+[32]*4)
        self.assertEqual(len(self.info['pauses']),23)
        jp,en=[u.plan(side)[0]for side in (False,True)]
        self.assertEqual([i for i,(a,b)in enumerate(zip(jp,en))if a!=b],
                         [t+j for t in (117118,117278,118938,119418,119578,119738)for j in range(3)])
        self.assertEqual(self.trial[0x75c96f],0)

    def test_controls(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=1525,pairs=5,frames=24590,panels=120,marks=327))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(c.ROOT/'index.html').read_text())
        images=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(images),54)
        self.assertTrue(all((c.ROOT/p).is_file()for p in images))
