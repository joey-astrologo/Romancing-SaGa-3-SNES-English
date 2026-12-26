"""Monika's six voyage scripts and three timed captions."""
import re
import unittest
from tools import larkspur_ship_check as q

u,s=q.u,q.s


class Voyage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=s.parent.read()
        cls.cart=s.build(cls.parent)
        cls.info=s.event(cls.parent)

    def test_only_passage_marks_and_selectors(self):
        self.assertEqual(s.r.sha(self.cart),s.SHA)
        self.assertEqual(len(self.info['marks']),197)
        self.assertEqual(self.info['events'],{
             0x4b2:(0x7312c0,0x731309),0x4b6:(0x73130a,0x73133b),0x4b7:(0x73133c,0x731364),
             0x4b5:(0x7318a8,0x7319f1),0x4b8:(0x7319f2,0x731a63),0x4ba:(0x731e38,0x73206f)})
        self.assertEqual(s.LINES,(48138,48205,48219,48222,48232,48240,48271,48329,48354))
        self.assertEqual(self.cart[:0xffdc],self.parent[:0xffdc])
        self.assertEqual(self.cart[0xffe0:0x40ffdc],self.parent[0xffe0:0x40ffdc])
        self.assertEqual(self.cart[0x420000:0x720000],self.parent[0x420000:0x720000])
        self.assertEqual(self.cart[0x732458:],self.parent[0x732458:])

    def test_guard_source_and_prior_entries(self):
        for n,(lo,z)in s.BOUNDS.items():
            for pc in [s.f.slot(n),0x3b0000+lo,0x3b0000+z-1,*([s.PRIOR[n][0]]if n in s.PRIOR else [])]:
                bad=bytearray(self.parent)
                bad[pc]^=128
                with self.subTest(event=n,pc=pc),self.assertRaises(ValueError):
                    s.source(bad)
        with self.assertRaises(ValueError):
            s.event(self.cart)

    def test_waits_and_continuation(self):
        at=self.info['events']
        self.assertEqual(self.cart[at[0x4b8][0]:at[0x4b8][0]+46],self.parent[0x3b4236:0x3b4264])
        self.assertEqual(self.cart[at[0x4b5][0]:at[0x4b5][0]+8],s.h('3380af04be35f582'))
        self.assertEqual(self.cart[0x7319a8:0x7319ae],s.h('33be072e2e2c'))
        self.assertEqual(self.cart[at[0x4ba][1]-55:at[0x4ba][1]],self.parent[0x3b4386-55:0x3b4386])
        self.assertEqual(self.info['waits'],{(48329,0):0x731e89,(48329,1):0x731f8a})
        for pc in self.info['waits'].values():
            self.assertEqual(self.cart[pc],0x2c)

    def test_approach(self):
        base=s.FINAL/'approach'
        self.assertEqual((base/'sha256.txt').read_text(),s.parent.SHA)
        self.assertEqual(base.with_suffix('.keys').read_bytes(),u.start()+bytes([255])*10)
        self.assertEqual(s.r.sha((base/'field.tsv').read_bytes()),'639aa495f025de2b65d1c17ff1644be35e970791c7391874d243feb41969e01f')
        self.assertEqual(s.r.sha((base/f'w{u.START}.bin').read_bytes()),u.RAM)
        for key in u.ROUTES:
            self.assertEqual(u.plan(key,False),u.plan(key,True))

    def test_routes(self):
        self.assertEqual(q.verify(),dict(probes=147912,hits=1001,legacy=7069,selectors=3072,frames=16330,
                                         panels=16,visits=6,durations=[37,135,71]))
        self.assertEqual(q.joined(s.FINAL/'trial',self.cart,s.SHA),dict(visits=6,frames=16330,screens=23))

    def test_report(self):
        html=q.gallery()
        self.assertEqual((s.FINAL/'index.html').read_text(),html)
        for href in re.findall(r'href="([^"]+)"',html):
            self.assertTrue((s.FINAL/href).is_file(),href)
