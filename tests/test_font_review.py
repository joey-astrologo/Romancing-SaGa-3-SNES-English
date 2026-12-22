"""Font candidates must preserve event control flow and the approved pilot."""
from dataclasses import replace
import unittest

from tools import cartridge, font_review as review, latin, lettering, regression as r


class FontReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = review.source()
        cls.trials = {k:review.build(cls.src,g) for k,g in lettering.FACES.items()}

    def test_repacking_pilot_is_identical(self):
        pilot = self.trials["Pilot"]
        self.assertEqual(pilot[0], self.src[0])
        self.assertEqual(pilot[-1]["changed_bytes"],0)
        self.assertEqual(r.sha(pilot[0]),"d02bb190b9e4ac54cf5ee6cdd59432a3bc9cfb39aa7b05e43ca3a148270c6aa7")
        self.assertEqual(len({r.sha(t[0]) for t in self.trials.values()}),4)

    def test_ink_and_borders_stay_inside_the_tiles(self):
        for key,face in lettering.FACES.items():
            self.assertEqual(face.keys(),latin.OPENING.keys())
            for c in face:
                ink,advance = latin.letter(c,face)
                self.assertEqual(bool(ink),c!=" ")
                self.assertTrue(all(0<=x<advance-1 and 1<=y<=14 for x,y in ink),(key,c))
            self.assertLessEqual(latin.compose("Sarah",face)[1],32)
            self.assertEqual(len(cartridge.alphabet(face)[1]),36*64)
            for _,width,tiles in self.trials[key][3]:
                self.assertLessEqual(width,128)
                self.assertEqual(len(tiles),512)

    def test_controls_and_default_name(self):
        def control(page):
            return [(p,t) for p,t in page.dispatches() if not 0x50<=t[0]<=0x5f]
        for key,(image,records,pages,_,stats) in self.trials.items():
            self.assertEqual(stats["stock_ranges"],3072)
            self.assertEqual(len(pages),9)
            self.assertEqual([(p,n,i.op) for p,n,i in records],[(p,n,i.op) for p,n,i in self.src[4]])
            for page,orig in zip(pages,self.src[5]):
                self.assertEqual((page.start,page.lines,control(page)),(orig.start,orig.lines,control(orig)))
                for pos,token in page.dispatches():
                    self.assertTrue(image.startswith(token,pos))
            self.assertEqual(latin.compose(pages[4].lines[-1],pages[4].glyphs)[1],107 if key=="Pilot" else 112)
            self.assertEqual(image[0x3A5A00:0x3A5A80],review.name_window.default_masks("Sarah",lettering.FACES[key]))

    def test_rejects_missing_glyph_and_wide_letter(self):
        bad = lettering.ROUND.copy()
        del bad["?"]
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            review.build(self.src,bad)
        bad = dict(lettering.BOLD,l=(1,"ff"*10))
        with self.assertRaisesRegex(ValueError,"overflow"):
            review.build(self.src,bad)

    def test_broken_reference_row(self):
        page = self.src[5][0]
        with self.assertRaisesRegex(ValueError,"Changed opening row"):
            review.reletter(replace(page,tokens=page.tokens[1:]),{c:lettering.ROUND[c] for c in self.src[6]})

    def test_trace_checks_marker_order_and_value(self):
        trial = self.trials["Round"]
        rows = [(n,"step",f"{pc:06X} {value:02X}") for n,(pc,value) in enumerate(review.markers(trial,True))]
        self.assertEqual(len(list(review.normalized(rows,trial,True))),len(rows))
        with self.assertRaisesRegex(ValueError,"reordered"):
            list(review.normalized(rows[:-1],trial,True))
        rows[0] = (0,"step","FCE0F7 51")
        with self.assertRaisesRegex(ValueError,"Wrong block"):
            list(review.normalized(rows,trial,True))

    def test_all_views_use_native_frame_bounds(self):
        self.assertEqual(len(review.SCENES),13)
        self.assertEqual(len({s[1] for s in review.SCENES}),13)
        for _,location,x,y,_ in review.SCENES:
            self.assertIn(location.split("/")[0],review.ROUTES)
            self.assertTrue(0<=x<=256-176 and 0<=y<=224-68)
