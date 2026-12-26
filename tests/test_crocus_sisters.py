import unittest
from tools import crocus_sisters_check as c

g,u=c.g,c.u


class LoanneSisters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=g.parent()
        cls.info=g.event(cls.parent)
        cls.image=g.build(cls.parent)

    def test_words_and_storage(self):
        g.source(self.parent)
        self.assertEqual(set(g.PAGES),{49674,49686,49688,49695,49705,49719,49745,49750})
        self.assertEqual(g.r.sha(self.image),u.SHA)
        self.assertEqual(g.primula.validate_layer(self.parent,self.info),760)
        self.assertEqual(self.info['events'],{0x47c:(0x4f83c8,0x4f861c),0x47e:(0x4f861d,0x4f86bf)})
        self.assertEqual(self.image[0x3b29ee:0x3b2b35],self.parent[0x3b29ee:0x3b2b35])
        self.assertEqual(self.image[0x4f83c8:0x4f83cd],g.h('047d294f40'))
        self.assertIn(g.h('312a2a2f047e28'),self.image[g.FIRST:0x4f861c])
        self.assertTrue(self.image[g.FIRST:0x4f861c].endswith(g.h('2a2a480003ff3c011720400001320b39')))
        self.assertTrue(self.image[0x4f861d:0x4f86bf].endswith(g.h('2a2a363100480003ff6e0117202b20')))

    def test_names(self):
        a=self.info['name']
        self.assertEqual(a,0x4f85a1)
        self.assertEqual(self.image[a:a+5],g.h('4f5c020d0d'))
        self.assertEqual(self.image[a+16:a+18],g.h('4e14'))
        for i in range(5):
            at=a+18+4*i
            self.assertIn(at,self.info['marks'])
            self.assertEqual(self.image[at:at+4],bytes([0x50+i,255,254,128+g.f.batch.CODES['?']]))
        case=('thomas',1,150,'WWWWWWWW')
        self.assertEqual(c.screens(case)[7][0][-1],'WWWWWWWW?')
        with self.assertRaisesRegex(ValueError,'Ink'):
            c.ink(u.folder(u.ROOT,case,True),('thomas',1,150,'stock'),u.inputs(case,True)[1][6:])

    def test_guards(self):
        for address in (0x3b29f3,0x3b2a16,0x3b2a9d,0x3b2b00):
            bad=bytearray(self.parent)
            bad[address]^=1
            with self.assertRaisesRegex(ValueError,'Wrong pub scripts'):
                g.source(bad)
        for address in (g.FIRST,g.f.slot(0x47e),0x745049):
            bad=bytearray(self.parent)
            bad[address]^=1
            with self.assertRaisesRegex(ValueError,'Expected Crocus'):
                g.event(bad)
        with self.assertRaisesRegex(ValueError,'Unexpected sisters layer'):
            c.verify(image=self.parent)

    def test_controller(self):
        self.assertEqual(g.r.sha(u.approach()),'abe1e6587e26cd4bf072d6bb1a2bcba6120509a316a272a069dbb795076598eb')
        self.assertEqual(u.approach()[:99000],u.s.approach('sarah')[:99000])
        for case in u.CASES:
            a,b=[u.inputs(case,x)[0]for x in (False,True)]
            self.assertEqual(a[:u.ENTRY],u.approach())
            self.assertEqual(len(a),len(b))
            self.assertEqual([i for i in range(len(a))if a[i]!=b[i]],
                             [i+j for i in u.schedule(case,True)[-1]for j in range(3)])

    def test_route(self):
        self.assertEqual(c.verify(),dict(pairs=14,natural=8,assisted=6,ticks=257114,panels=128,marks=144,waits=12))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())
