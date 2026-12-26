"""Guard the two Godwin branches and the player name at recruitment."""
import re
import unittest
from tools import larkspur_rescue_check as c

s,u=c.s,c.u


class Rescue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.b.read()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_slots(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x4a5:(0x7566f8,0x756800),0x4a6:(0x758000,0x7582ba),
                                             0x4a7:(0x759610,0x7596b5)})
        self.assertEqual([(p,len(v))for p,v in self.info['edits']],
                         [(0x411739,5),(0x7566f8,265),(0x74b92f,34),(0x41173e,5),
                          (0x758000,699),(0x71ad10,88),(0x411743,5),(0x759610,166),(0x71afd2,21)])
        self.assertEqual(self.trial[0x3b0000:0x3d0000],self.base[0x3b0000:0x3d0000])
        self.assertEqual(self.trial[0x436d76:0x436ff1],self.base[0x436d76:0x436ff1])
        self.assertEqual(self.info['lines'],(47293,47300,47305,47327,47341,47355,47363,47381))
        for n,(first,end)in self.info['events'].items():
            post=s.h(s.POST[n])
            self.assertEqual(self.trial[end-len(post):end],post)
            self.assertEqual(self.base[s.BOUNDS[n][1]-len(post):s.BOUNDS[n][1]],post)

    def test_guards(self):
        for z,t in s.BOUNDS.values():
            for k in (z,t-1):
                changed=bytearray(self.base)
                changed[k]^=1
                with self.subTest(k=k),self.assertRaises(ValueError):
                    s.source(changed)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_routes(self):
        for k in u.NATURAL:
            self.assertFalse(u.changes(k,'stock'))
        for k in u.ROLES:
            self.assertEqual(u.plan(k,True),u.plan(k,False))
            self.assertEqual(u.changes(k,'stock')[0xda2a],bytes([216]))
        a,b=[u.plan('rescue',v)[0]for v in (True,False)]
        self.assertEqual([n for n,(x,y)in enumerate(zip(a,b))if x!=y],[143570,143571,143572])
        self.assertEqual(a[143570:143573],bytes([255])*3)
        self.assertEqual(u.approach(False),u.plan('walk')[0][:u.FAR])
        self.assertEqual(u.approach(True),a[:u.NEAR])

    def test_evidence(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=5309,
                                        pairs=10,frames=18117,panels=36,marks=220))

    def test_report(self):
        html=c.gallery()
        self.assertEqual(html,(s.FINAL/'index.html').read_text())
        links=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(links),45)
        self.assertTrue(all((s.FINAL/link).is_file()for link in links))
