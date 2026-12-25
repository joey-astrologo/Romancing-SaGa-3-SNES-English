"""Fresh Anise controls, concurrent panels and assisted replays."""
import json
from unittest import TestCase, skipUnless

from tools import anise_combat as c


class AniseCombat(TestCase):
    def test_controller(self):
        original=c.n.th.tape()
        self.assertEqual(c.buttons(),c.anise.road.readable(original))
        self.assertEqual(len(c.buttons()),137415)
        self.assertNotEqual(c.buttons(),original)
        self.assertEqual(c.buttons()[:123059],original[:123059])

    def test_intervals(self):
        self.assertEqual(len(c.FRAMES),14880)
        self.assertEqual(c.FRAMES,tuple(sorted(set(c.FRAMES))))
        self.assertEqual(len(c.LOWER),345)
        self.assertEqual(len(c.PECK),34)
        self.assertEqual(len(c.LOBO),32)
        self.assertEqual(len(set(c.LOWER)&set(c.PECK)),31)
        self.assertTrue(set(c.LOBO).isdisjoint(c.LOWER))
        self.assertEqual(c._band(90978),[(32,7,64)])
        self.assertEqual(c._band(90981),[(32,7,64),(56,199,88)])
        self.assertEqual(c._band(91012),[])
        self.assertEqual(c._band(95386),[(40,135,40)])

    def test_unrelated_pixels(self):
        frame=bytes(114688)
        for t,left,top,width in ((90981,32,7,64),(90989,56,199,88),(95386,40,135,40)):
            changed=bytearray(frame)
            for x,y in ((left,top),(left+width-1,top+15)):
                changed[y*512+2*x]=1
                c._check_delta(t,frame,changed)
            for x,y in ((left-1,top),(left+width,top),(left,top-1),(left,top+16)):
                wrong=changed.copy()
                wrong[y*512+2*x]=1
                with self.assertRaises(ValueError):
                    c._check_delta(t,frame,wrong)
        with self.assertRaises(ValueError):
            c._check_delta(90980,frame,frame[:-1]+b"\x01")

    @skipUnless((c.anise.ROOT/"test.sfc").exists(),"requires private Anise")
    def test_join(self):
        base,image=c.pair_images()
        self.assertEqual(c.r.sha(base),c.BASE)
        self.assertEqual(c.r.sha(image),c.SHA)
        self.assertNotEqual(c.BASE,c.anise.DIGESTS["no-road"])
        self.assertEqual(c.BASE,c.anise.DIGESTS["no-names"])

    @skipUnless((c.ROOT/"results.json").exists(),"requires paired combat evidence")
    def test_capture(self):
        saved=json.loads((c.ROOT/"results.json").read_text())
        self.assertEqual(saved,c.verify())
        self.assertEqual(saved["thomas"]["visible"],380)
        self.assertEqual(saved["khalid"]["visible"],128)
        self.assertEqual(len(saved["monika"]),2)
        self.assertEqual(len(saved["panels"]),11)
        self.assertEqual(len(saved["guards"]),4)
