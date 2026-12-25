"""Exercise both growth message layouts against the corrected item reader."""
import unittest
from tools import coriander_growth as g


class Growth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=g.parent()

    def test_lockstep(self):
        for layout in g.CART:
            image=g.apply(self.base,layout)
            self.assertEqual(g.r.sha(image),g.CART[layout])
            self.assertEqual(image[0x2ced8:0x2ceea],self.base[0x2ced8:0x2ceea])
            self.assertEqual(image[0x61e230:0x61e260],self.base[0x61e230:0x61e260])
            self.assertEqual(image[0x61d830:0x61d8bd],self.base[0x61d830:0x61d8bd])
            self.assertEqual(image[0x2cdde:0x2cde2],g.h('2200e461'))
            self.assertEqual(image[0x2ce3b:0x2ce3f],g.h('2210e361'))
            with self.assertRaises(ValueError):
                g.edits(image,layout)

    def test_common_art(self):
        wide,high=(dict(g.recipe(k))for k in 'AB')
        self.assertEqual({a for a in wide if wide[a]!=high[a]},{0x61e500,0x61ea00})
        self.assertEqual((len(wide[0x61ea00]),len(high[0x61ea00])),(704,1280))
        self.assertEqual((len(wide[0x61e600]),len(wide[0x61e800])),(384,480))
        with self.assertRaises(ValueError):
            g.recipe(None)

    def test_refuse_modified_input(self):
        for addr in (0x2cdd7,0x2ce3b,0x3d9822,0x21e310,0x61e400,0x61eeff):
            img=bytearray(self.base)
            img[addr]^=1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                g.edits(img,'B')
        with self.assertRaises(ValueError):
            g.edits(self.base[:0x8000]+g.h('28e361')+self.base[0x8003:],'A')

    def test_positions(self):
        self.assertEqual((len(g.VIDEO),len(g.RAM)),(66,148))
        self.assertTrue(set(g.VIDEO)<=set(g.RAM)<=set(g.b.frames.STEPS))
        self.assertTrue(set(g.PICTURES)<=set(g.VIDEO))
        self.assertFalse(set(g.VIDEO)&set(g.b.VIDEO))
        self.assertEqual([g.VIDEO[k]for k in sorted(g.PICTURES)],[331,326,331,330,330])

    @unittest.skipUnless((g.ROOT/'comparison.html').exists(),'Requires local Thomas comparison')
    def test_replays_and_pictures(self):
        path=g.compare()
        self.assertEqual(path.read_text().count('data:image/png;base64,'),5)
        for name in ('single','second'):
            self.assertEqual((g.ROOT/name/'index.html').read_text().count('data:image/png;base64,'),10)
