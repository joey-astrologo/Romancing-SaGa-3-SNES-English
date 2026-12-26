import unittest
from tools import larkspur_storm_check as q

s,u=q.s,q.u


class Reunion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()
        cls.info=s.event(cls.base)
        cls.cart=s.build(cls.base)

    def test_ship_script(self):
        self.assertEqual(s.r.sha(self.cart),s.SHA)
        self.assertEqual(self.info['events'],{0x4be:(0x733048,0x733229),0x4bf:(0x732d70,0x732e70)})
        self.assertEqual(self.info['waits'],{(48503,0):0x732e5e,(48473,0):0x733218})
        self.assertEqual(len(self.info['marks']),97)
        self.assertEqual(s.LINES,(48463,48473,48491,48496,48503))
        self.assertEqual(self.cart[0x420000:0x720000],self.base[0x420000:0x720000])
        self.assertEqual(self.cart[0x730000:0x732d70],self.base[0x730000:0x732d70])
        for n,(a,z)in self.info['events'].items():
            pre,end=s.BOUNDS[n]
            raw=self.base[0x3b0000+pre:0x3b0000+end]
            self.assertEqual(self.cart[a:z].count(s.h('1e5017302b401e001732')),1)
            self.assertTrue(self.cart[a:z].endswith(raw[raw.index(s.h('2c2a')):]))

    def test_occupied(self):
        for n,(a,z)in s.BOUNDS.items():
            for pc in (s.f.slot(n),0x3b0000+a,0x3b0000+z-1):
                bad=bytearray(self.base)
                bad[pc]^=1
                with self.assertRaises(ValueError):
                    s.source(bad)
        with self.assertRaises(ValueError):
            s.event(self.cart)

    def test_visits(self):
        self.assertEqual(s.r.sha((s.ROOT/'monika/field.tsv').read_bytes()),
                         '751f27a4770e4bbc0755ca63f1dec9952d7c603bc537b8496490e427bd4e7ff0')
        for lead in u.LEADS:
            self.assertEqual(s.r.sha(u.state(lead).read_bytes()),u.STATE[lead])
        self.assertEqual(q.verify(),dict(probes=147912,hits=1603,legacy=7069,selectors=3072,frames=9876,panels=20,visits=10))
        self.assertEqual(q.joined(s.FINAL/'trial',self.cart,s.SHA),dict(visits=10,frames=9876,screens=30))

    def test_gallery(self):
        self.assertEqual(q.gallery(),(s.FINAL/'index.html').read_text())
