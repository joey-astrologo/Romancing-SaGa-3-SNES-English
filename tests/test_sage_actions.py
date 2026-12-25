"""Julian's two additional skill panels in the ordinary forest battle."""
from unittest import TestCase,skipUnless
from tools import sage_actions as s

private=(s.t.ALIGNED/"test.sfc").is_file()


class SageActions(TestCase):
    def test_frames(self):
        self.assertEqual(s.START,(21083,23165))
        self.assertEqual(set(s.VISIBLE),{*range(21086,21120),*range(23170,23204)})
        self.assertEqual(len(s.STEPS),4026)
        for start,end in s.RESIDUE:
            self.assertTrue(set(range(start,end+1))<=set(s.STEPS))

    def test_words(self):
        self.assertEqual(s.META["slice"][:6],(0x2874,0x153d,3,80,"Brusque Slice",(3,8)))
        self.assertEqual(s.META["head"][:6],(0x29fa,0x155b,8,120,"Headsplitter",(29,29)))
        for name,record in s.META.items():
            _,_,cells,width,title,gaps,*_=record
            actual,pixels=s.q.a.b.layout(title,width)
            self.assertEqual(actual,gaps)
            self.assertTrue(all(0<x<width-1 and 0<y<15 for x,y in pixels))
            if name=="head":
                self.assertEqual(width,cells*16-8)
                self.assertEqual(len(s.q.a.pack(title,width,gaps)),512)

    @skipUnless(private,"requires private aligned Thyme")
    def test_composition(self):
        base=s.parent()
        image=s.apply(base)
        self.assertEqual(s.r.sha(image),s.SHA)
        self.assertEqual(s.pair_images(base,image),(base,image))
        chunks=s.edits(base)
        self.assertEqual(chunks,sorted(chunks))
        self.assertTrue(all(pc+len(data)<=next_pc for (pc,data),(next_pc,_)in zip(chunks,chunks[1:])))
        self.assertTrue(all(0x5edb00<=pc<pc+len(data)<=0x5eee00 for pc,data in chunks))
        self.assertEqual(image[0x5ee000:0x5eea00],base[0x5ee000:0x5eea00])
        self.assertEqual(image[0x3a5e16:0x3a5e7a],base[0x3a5e16:0x3a5e7a])
        for operand,dest in ((0x5edb25,0xea00),(0x5edb36,0xea20),(0x5edba7,0xea40)):
            self.assertEqual(image[operand-1],0xd0)
            branch=operand+1+image[operand]
            self.assertEqual(image[branch:branch+3],b"\x4c"+s.q.word(dest))
        with self.assertRaises(ValueError):
            s.apply(image)

    @skipUnless(private,"requires private aligned Thyme")
    def test_read_guards(self):
        image=bytearray(s.parent())
        for pc in (0x5edb25,0x5edbc9,0x1edb73,0x5ee001,0x1eec00,0x5eedff,0x3d29fa,
                   0x3d2874,0x2f2f70,0x2f4830,0x3a5e65):
            image[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                s.guard(image)
            image[pc]^=1
        image[0x655550:0x655553]=bytes.fromhex("00ea5e")
        with self.assertRaisesRegex(ValueError,"reference"):
            s.guard(image)

    @skipUnless((s.ROOT/"results.json").is_file(),"requires paired Sage captures")
    def test_controls(self):
        import json
        report=s.verify(s.ROOT,s.parent(),s.apply(s.parent()),prior=True)
        self.assertEqual(report,json.loads((s.ROOT/"results.json").read_text()))
        self.assertEqual(report["prior"],{"thomas":4150,"khalid":3470})
        self.assertEqual(report["mesen"],dict(slice=[-12,200],head=[-16,-16],old=[0,0],
                                              reject=[94,188],spare=[146,186]))
        self.assertEqual(report["julian"]["temporary"],766)
        self.assertEqual(report["julian"]["visible"],68)
        self.assertEqual(report["julian"]["video"],25301)

    def check_combined(self,folder,control,trial):
        import json
        root=folder/"combat"
        report=s.verify(root,control,trial,prior=True)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(report,json.loads((s.ROOT/"results.json").read_text()))
        self.assertEqual((root/"index.html").read_bytes(),(s.ROOT/"index.html").read_bytes())
        for filename in ("states.z","dialogue.tsv","core.json"):
            self.assertEqual((root/"trial/julian"/filename).read_bytes(),
                             (folder/"routes/julian"/filename).read_bytes())
        self.assertEqual(report["prior"],{"thomas":4150,"khalid":3470})
        with self.assertRaises(ValueError):
            s.pair_images(control,s.apply(s.parent()))

    @skipUnless((s.r.WORK/"sage/combined/combat/results.json").is_file(),"requires first Sage trial")
    def test_earlier_trial(self):
        from tools import sage
        trial=(sage.FIRST/"test.sfc").read_bytes()
        control=(sage.FIRST/"no_battle.sfc").read_bytes()
        self.assertEqual(s.r.sha(trial),sage.REJECTED)
        self.assertEqual(s.r.sha(control),"382244a626a9ef649da8b852f768374c6b35576f2018c8eabeb21e4fd3f47b17")
        self.check_combined(sage.FIRST,control,trial)

    @skipUnless((s.r.WORK/"sage/timed/combat/results.json").is_file(),"requires timed Sage trial")
    def test_timed_trial(self):
        from tools import sage
        trial=(sage.TIMED/"test.sfc").read_bytes()
        control=(sage.TIMED/"no_battle.sfc").read_bytes()
        self.assertEqual(s.r.sha(trial),sage.PREVIOUS)
        self.assertEqual(s.r.sha(control),"940f060067237502ea4520e01a44d260a777e0f50812d1d773860d212c88bd57")
        self.check_combined(sage.TIMED,control,trial)

    @skipUnless((s.r.WORK/"sage/aligned/combat/results.json").is_file(),"requires aligned Sage trial")
    def test_combined(self):
        from tools import sage
        self.check_combined(sage.FINAL,sage.read("no_battle"),sage.read())
