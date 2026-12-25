import json
import unittest
from tools import carob_check as study

c=study.c


class Carob(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.parent()

    def test_source_routes_and_semantics(self):
        info=c.event(self.base)
        cart=c.build(self.base)
        self.assertEqual(c.r.sha(cart),study.SHA)
        self.assertEqual(info['events'],{0x493:(0x53e250,0x53e297),0x483:(0x53e300,0x53e3d3)})
        self.assertEqual(cart[0x3b2903:0x3b33d3],self.base[0x3b2903:0x3b33d3])
        self.assertEqual(cart[0x53e250:0x53e25b],self.base[0x3b33bd:0x3b33c8])
        self.assertEqual(cart[0x53e295:0x53e298],c.h('2c2400'))
        self.assertEqual(cart[0x53e360:0x53e365],c.h('2c04932526'))
        self.assertEqual(cart[0x53e38e:0x53e397],self.base[0x3b2d82:0x3b2d8b])
        self.assertEqual(cart[0x53e3c2:0x53e3d3],self.base[0x3b2d96:0x3b2da7])
        self.assertEqual(len(set(info['marks'])),51)

    def test_guards(self):
        for p in (0x67a50a,0x3d1480,0x3d1c50,0x3b2d77,0x3b33c0,*[x[0]for x in c.REGIONS],
                  *[c.t.c.home.slot(k)for k in c.NATIVE]):
            bad=bytearray(self.base)
            bad[p]^=1
            with self.subTest(address=hex(p)),self.assertRaises(ValueError):
                c.build(bad)

    def test_comparisons(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.ROOT/'results.json').read_text()))
        self.assertEqual(study.gallery(data),(study.ROOT/'index.html').read_text())
        self.assertEqual((len(data['cases']),data['pictures'],data['windows'],data['frames']),(120,1248,598,123780))
        self.assertEqual(sum(x['choice'] for x in data['cases']),60)
        self.assertEqual(sum(x['caller']=='482' for x in data['cases']),108)
        root=study.ROOT/'trial/482/493'
        a,b=[study.v.pixels(root/n/'150/0/page0.png')for n in ('stock','Julian')]
        self.assertEqual(a.tobytes(),b.tobytes())
        with self.assertRaisesRegex(ValueError,'Different ink'):
            study.lettering(a,32,39,('Julian',*c.LINES[49976][1:]))
        with self.assertRaisesRegex(ValueError,'Different ink'):
            study.lettering(study.v.pixels(root/'stock/150/1/page2.png'),64,135,
                            (c.LINES[50701][1],*c.LINES[49986],*c.LINES[49990]),1)
