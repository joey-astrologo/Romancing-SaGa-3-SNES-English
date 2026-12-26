"""Independent Yarmouth title and diagnostic spoken moves on Verbena."""
import unittest

from tools import verbena_speed_review as g

v,w=g.v,g.w


class VerbenaSpeed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=v.verbena.read()
        cls.title=v.apply(cls.base)
        cls.speech=w.apply(cls.title)

    def test_layers(self):
        self.assertEqual(v.r.sha(self.title),v.SHA)
        self.assertEqual(v.r.sha(self.speech),w.SHA)
        self.assertEqual(self.title[0x5eea24]+0x5eea25,0x5eea2d)
        self.assertEqual(self.title[0x5eea2d:0x5eea36],v.h('e06c2b d0e2 5c00ae6d'))
        self.assertEqual(self.speech[0x5edea9]+0x5edeaa-256,0x5ede80)
        for image,layer in [(self.title,v),(self.speech,w)]:
            with self.assertRaises(ValueError):
                layer.guard(image)

    def test_static_protection(self):
        for layer,image,mutations in [(v,self.base,[0x3d2b6c,0x6dae00,0x2daf13,0x5eea2d,0x5edb21,0x2cc78,
                                  (0x410000,'ffad6d0200'),(0x5050,'af12af6d')]),
                               (w,self.title,[0x6db211,0x2db427,0x5ef906,0x5edea9,0x2cc1a,0x20707,0x3d2b94,
                                  (0x410000,'ffb36d0200'),(0x5050,'bf12b46d')])]:
            for addr in mutations:
                bad=bytearray(image)
                if isinstance(addr,tuple):
                    pc,hexdata=addr
                    bad[pc:pc+len(hexdata)//2]=v.h(hexdata)
                else:
                    bad[addr]^=1
                with self.subTest(address=addr),self.assertRaises(ValueError):
                    layer.guard(bytes(bad))

    def test_shape_and_mark(self):
        ink=v.q.a.b.layout(v.TITLE,136)[1]
        self.assertEqual((len(ink),min(x for x,y in ink),max(x for x,y in ink)),(299,39,94))
        self.assertEqual(len(v.mask()),576)
        for i,row in enumerate(w.ROWS):
            name,mark=row[4],row[7]
            pts=w.o.d.points(name,mark)
            left,right=w.PAPER[i]
            self.assertEqual((min(x for x,y in pts)-left,right-mark-1),g.b.GAPS[i])
            self.assertEqual(mark-max(x for x,y in pts if x!=mark),4)
            tiles=w.tiles(i)
            self.assertEqual(len(tiles),row[-3]*2)
            if i:
                for y in range(16):
                    off=w.o.d.center.at(232-row[8],y,row[9])
                    self.assertEqual(tiles[off:off+2],b'\x0a\xfe')

    def test_captured_calls(self):
        self.assertEqual(g.s.draws(g.s.run.ROOT,self.base,self.title)['calls'],17)
        calls=g.b.draws(w.FINAL,self.title,self.speech)
        self.assertEqual(len(calls),25)
        for case in w.probe.PRIOR:
            self.assertEqual(calls[case],[0,0])
        self.assertEqual(sum(len(rows)for rows in g.b.CASTS.values()),13)

    def test_verified_pair(self):
        main=g.s.verify()
        spoken=g.b.verify()
        self.assertEqual(main['trial'],spoken['control'])
        self.assertEqual(main['cold']['frames'],54350)
        self.assertEqual(main['changed']['rush'],34)
        self.assertEqual(sum(row['visible']for row in spoken['cases'].values()),416)
        self.assertEqual(spoken['cpu'],24)
        page=g.gallery(v.ROOT,g.s.run.ROOT,w.FINAL)
        self.assertEqual(page.count('<section>'),14)
        self.assertIn('Mikhail',page)
