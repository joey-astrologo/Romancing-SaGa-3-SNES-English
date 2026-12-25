from unittest import TestCase
from tools import pidona_rooms as q, latin


class PidonaRooms(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.SOURCE.read_bytes()
        cls.info=q.compile_event(cls.base)
        cls.image=q.build(cls.base)

    def test_source_and_allocations(self):
        self.assertEqual(q.source(),[40257,40275,40277,40279,40928])
        self.assertEqual(q.r.sha(self.image),q.SHA)
        self.assertEqual(q.c.s.redwood.h.myules.catalpa.add_scene(self.base,self.base,q)[0],self.image)
        self.assertEqual(self.info['events'],{0x86c:(0x533000,0x533100),0x87e:(0x533101,0x533188)})
        self.assertEqual(q.p.p.x.markers(self.image),self.info['bits'])
        self.assertEqual(len(set(self.info['marks'])),55)
        self.assertEqual(self.image[0x3c3949:0x3c4209],self.base[0x3c3949:0x3c4209])
        self.assertEqual(self.image[0x5330f6:0x533100],self.base[0x3c39bb:0x3c39c5])
        self.assertEqual(self.image[0x533129:0x533188],self.base[0x3c4131:0x3c4190])
        with self.assertRaisesRegex(ValueError,'corrected Cinnamon'):
            q.build(self.image)

    def test_live_digits(self):
        for pattern,slot,offset in [("It'll be {} aurums for",2,0x5de680),('the {} of you.',1,0x5de900)]:
            for i in range(10):
                text=pattern.format(i)
                font=q.p.a.batch.FONT
                art=latin.compose(text,font)[0]
                baseline=latin.compose(pattern.format(2),font)[0]
                self.assertTrue(all(x//16==slot for x,y in art^baseline))
                blocks=(q.p.a.batch.width(text)+15)//16
                masks=q.p.a.name_window.default_masks(text,font,blocks)
                self.assertEqual(self.image[offset+64*i:offset+64*(i+1)],masks[slot*64:slot*64+64])
                if 1<=i<=6:
                    before,after=text.split(str(i))
                    left=latin.compose(before.rstrip(),font)[0]
                    first=max(x for x,y in left)
                    mid=min(x for x,y in art if x>first)
                    last=max(x for x,y in latin.compose(before+str(i),font)[0])
                    self.assertEqual((mid-first-1,min(x for x,y in art if x>last)-last-1),(5,5))

    def test_playthroughs(self):
        v=q.verify()
        self.assertEqual(v['routing']['bank53'],2632)
        cases=v['cases']
        self.assertEqual(len(cases),9)
        self.assertEqual(cases['quote']['ink']['choice'],2117)
        self.assertEqual(cases['paid']['money'],[2100,2098])
        self.assertEqual(cases['gift']['money'],[2100,2100])
        self.assertEqual(cases['paid']['wp'],cases['gift']['wp'])
        self.assertEqual(cases['ordinary']['release'],cases['paid']['release'])
        self.assertEqual(cases['gift']['position'],['305','104','168'])
        self.assertEqual(cases['short']['events'][-1],'884')
        self.assertEqual(cases['back']['release'],cases['leave']['release'])
