"""Both dark-room routes, speakers, syllables and controller alignment."""
import re
import unittest
from tools import larkspur_dark_check as q

s,u=q.s,q.u


class DarkRoom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()
        cls.info=s.event(cls.base)
        cls.cart=s.build(cls.base)

    def test_provenance(self):
        self.assertEqual(s.r.sha(self.cart),s.SHA)
        self.assertEqual(self.info['events'],{0x4ab:(0x734068,0x734896),0x4ac:(0x737f48,0x738875),
                                              0x4b0:(0x730960,0x73097c),0x4b1:(0x73097d,0x730b2a)})
        self.assertEqual(len(self.info['marks']),804)
        self.assertEqual(len(set(self.info['lines'])),43)
        self.assertFalse(set(s.PREVIOUS_LINES)&set(self.info['lines']))
        self.assertFalse({47706,47724}&set(self.info['lines']))
        self.assertEqual(self.base[:0xffdc],self.cart[:0xffdc])
        self.assertEqual(self.base[0xffe0:0x40ffdc],self.cart[0xffe0:0x40ffdc])
        self.assertEqual(self.base[0x420000:0x720000],self.cart[0x420000:0x720000])
        s.p.validate(self.cart,self.info['marks'])

    def test_guards(self):
        for n,(first,end,_)in dict(s.NATIVE).items():
            for at in (first,end-1,s.f.slot(n)):
                edited=bytearray(self.base)
                edited[at]^=128
                with self.subTest(at=at),self.assertRaises(ValueError):
                    s.source(edited)
        for first,_,_ in s.PREVIOUS.values():
            edited=bytearray(self.base)
            edited[first]^=16
            with self.assertRaises(ValueError):
                s.source(edited)
        with self.assertRaises(ValueError):
            s.event(self.cart)

    def test_indirect_name(self):
        self.assertEqual(set(self.info['initials']),{0xa4,*range(0xe6,256)})
        at=self.info['fallback']
        self.assertEqual(self.cart[at:at+14],s.h('410019f34f2a00f3e92b20244a06'))
        at=self.info['restore']
        self.assertEqual(self.cart[at:at+7],s.h('410019f32b2024'))
        at=self.info['choice']
        self.assertEqual(self.cart[at:at+5],s.h('45000304ac'))
        self.assertEqual(self.cart[self.info['waits'][47686,0]-3:self.info['waits'][47686,0]+1],s.h('3c0a12a2'))

    def test_timing(self):
        self.assertEqual([u.difference('julian',n)for n in u.NAMES],[0,2,0,-3,4])
        self.assertEqual([u.difference('monika',n)for n in u.NAMES],[0,6,2,-4,10])
        for k in u.ROUTES:
            old,new=[u.plan(k,v)[0]for v in (False,True)]
            self.assertEqual(len(old),len(new))
            ticks=u.steps(k)
            presses=[ticks[47866,0],ticks[47784,0]+140]if u.u.three(k)else[ticks[47635,0],ticks[47692,1]]
            self.assertEqual({j for j,(x,y)in enumerate(zip(old,new))if x!=y},
                             {t+i for t in presses for i in range(3)})

    def test_replay(self):
        self.assertEqual(q.verify(),dict(probes=147912,hits=804,legacy=6002,selectors=3072,
                                         frames=175660,panels=510,pairs=20,offsets=7,initials=31))

    def test_gallery(self):
        html=q.gallery()
        self.assertEqual((q.ROOT/'index.html').read_text(),html)
        links=re.findall('<img src="([^"]+)"',html)
        self.assertEqual(len(links),108)
        self.assertTrue(all((q.ROOT/link).is_file()for link in links))
