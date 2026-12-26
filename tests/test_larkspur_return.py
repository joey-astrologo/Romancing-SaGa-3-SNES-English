"""The ordinary two- and three-person returns, plus both leads via Godwin."""
import re
import unittest
from tools import larkspur_return_check as c

s,u=c.s,c.u


class Audience(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_ownership(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x4ad:(0x75be80,0x75c083),0x4ae:(0x75f910,0x75fb49)})
        self.assertEqual([(p,len(v))for p,v in self.info['edits']],
                         [(0x411761,5),(0x75be80,516),(0x71b4e0,65),
                          (0x411766,5),(0x75f910,570),(0x71bc32,72)])
        self.assertEqual(self.info['lines'],(48001,48053,48083))
        self.assertEqual(self.trial[0x3b0000:0x3d0000],self.base[0x3b0000:0x3d0000])
        for n,(a,z)in self.info['events'].items():
            self.assertTrue(self.trial[a:z].startswith(s.h(s.PRE[s.JOBS[n][0]])))
            self.assertTrue(self.trial[a:z].endswith(s.h(s.POST[n])))

    def test_guards(self):
        for lo,hi in s.BOUNDS.values():
            for a in (lo,hi-1,lo+31):
                changed=bytearray(self.base)
                changed[a]^=1
                with self.subTest(a=a),self.assertRaises(ValueError):
                    s.source(changed)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_extra_pauses(self):
        for route in u.ENTRY:
            (jp,_),(en,shots)=(u.plan(route,e)for e in (False,True))
            differences=[i for i,(a,b)in enumerate(zip(jp,en))if a!=b]
            self.assertEqual(differences,[shots[n]+35+j for n in ((1,2,4)if u.three(route)else(1,2))for j in range(3)])
            self.assertEqual(len(en),len(jp))
            self.assertEqual(u.approach(route),en[:u.ENTRY[route]])

    def test_proofs(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=5605,pairs=14,
                                        frames=47057,panels=62,marks=162))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(s.FINAL/'index.html').read_text())
        links=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(links),34)
        self.assertTrue(all((s.FINAL/link).is_file()for link in links))
