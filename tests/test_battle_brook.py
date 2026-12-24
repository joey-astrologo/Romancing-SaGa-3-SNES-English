"""Check action labels against Bold and the original battle call sites."""
import unittest

from tools import battle_brook as b, vale_build


class BrookBattle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=vale_build.build()[1]
        cls.image=b.apply(cls.base)

    def test_guards_and_layout(self):
        self.assertEqual(b.r.sha(self.image),"50ed8451d6c53b2447f554f1a190874edb626a5422cb7e307e4eb32f75be2de0")
        spans=b.edits(self.base)
        self.assertTrue(all(pos+len(blob)<=nextpos for (pos,blob),(nextpos,_) in zip(spans,spans[1:])))
        self.assertEqual(self.image[0x23813:0x23817],bytes.fromhex("22 94 e3 d9"))
        self.assertEqual(self.image[0x2CC1A:0x2CC1E],bytes.fromhex("22 40 e5 d9"))
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xffde:0xffe0],"little"))
        for pos in (0x23813,0x2CC1A,0x3D287E,b.CODE,b.PANEL,b.BUBBLE):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                bad=bytearray(self.base)
                bad[pos]^=1
                b.edits(bad)

    def test_decode_all_panels_and_speech(self):
        for speech,start,count in ((False,b.PANEL,7),(True,b.BUBBLE,5)):
            pos=start
            labels=0
            for _,n,row,spoken,label in b.ROWS.values():
                if speech and not spoken:
                    continue
                span=16*(spoken if speech else n)
                edge=0 if speech else 16
                stride=span*2+edge
                points,width=b.latin.compose(label,b.batch.FONT)
                x0=(span-width)//2 if speech else 0
                expected={(x+x0,y) for x,y in points}
                actual=set()
                for x in range(span):
                    for y in range(16):
                        addr=pos+edge+(y//8)*stride+(x//8)*16+2*(y%8)
                        value=sum(((self.image[addr+i]>>(7-x%8))&1)<<i for i in range(2))
                        if value==1:
                            actual.add((x,y))
                        if speech:
                            self.assertIn(value,(1,2))
                self.assertEqual(expected,actual,label)
                if not speech:
                    self.assertLessEqual(width,span-(8 if n>=6 else 0))
                pos+=stride*2
                labels+=1
            self.assertEqual(labels,count)
            self.assertEqual(pos-start,len(dict(b.edits(self.base))[start]))

    def test_selection_routes(self):
        self.assertEqual(set(b.CASES[1:]),set(b.RESULTS))
        self.assertEqual(b.RESULTS["sweep"][:2],(110,26))
        self.assertEqual(b.RESULTS["punch"][-2:],(None,None))
        for case,(action,wp,_,_,enter,leave) in b.RESULTS.items():
            if enter:
                self.assertEqual(b.ROWS[case][0],0x27C0+10*action)
                self.assertIn(leave-enter,(0,1))
