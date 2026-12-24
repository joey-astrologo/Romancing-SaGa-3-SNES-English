"""Guard WP, item and currency awards, including native digit boundaries."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import maple_build, reward_willow as w


class WillowRewards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = maple_build.build()[1]
        cls.image = w.apply(cls.base)

    def test_layout_and_digit_call(self):
        self.assertEqual(w.r.sha(self.image),"db0c1432d9262a07e239d705d2d736c461b2f337a325064c3b4a8bdc02b38a90")
        spans = w.edits(self.base)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))
        self.assertEqual(self.image[0x2CF11:0x2CF4B],self.base[0x2CF11:0x2CF4B])
        self.assertEqual(self.image[0x2FDEF8:0x2FDEFD],bytes.fromhex("50 60 80 A0 C0"))
        self.assertIn(bytes.fromhex("5c da aa fe"),self.image[0x2FDE20:0x2FDEF8])
        self.assertEqual(self.image[0x3D9A56:0x3D9B27],self.base[0x3D9A56:0x3D9B27])

    def test_changed_sources_or_storage(self):
        for pos in (*w.SOURCES,*(a for a,_,_ in w.ROUTINES),*(a for a,_ in w.edits(self.base))):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                image = bytearray(self.base)
                image[pos] ^= 1
                w.edits(image)

    def test_mask_pixels(self):
        masks = w.strips()
        self.assertEqual(list(map(len,masks)),[240,240,176,176,176,176,160,160])
        for i,text,left,span in ((0,w.GAIN,21,120),(2,w.ITEM[0],0,80),(4,w.ITEM[1],0,80),(6,w.GOLD,2,80)):
            points,_ = w.latin.compose(text,w.batch.FONT)
            ink = {(x+left,y) for x,y in points}
            edge = {(x+u,y+v) for x,y in ink for u,v in ((1,0),(-1,0),(0,1),(0,-1))}
            self.assertTrue(all(0<=x<span and 0<=y<16 for x,y in edge))
            for y in range(16):
                data = masks[i+y//8]
                for x in range(span):
                    pos = (16 if i in (2,4) else 0)+16*(x//8)+2*(y%8)
                    value = sum(((data[pos+k]>>(7-x%8))&1)<<k for k in (0,1))
                    expected = 1 if (x,y) in ink else 2 if i==0 else 3 if (x,y) in edge else 2*((x+y)&1)
                    self.assertEqual(value,expected)

    def test_native_digit_preservation(self):
        masks = w.strips()
        for count,border in enumerate((0x180,0x1A0,0x1C0,0x1D0,0x1F0),1):
            with self.subTest(count=count),TemporaryDirectory() as tmp:
                folder = Path(tmp)
                before = bytearray(b"\x00\x55\x00\xaa"*256)
                (top,_),(bottom,_) = w.placements("gold",count)
                self.assertEqual(top,self.image[0x2FDEF7+count]+16)
                self.assertLessEqual(top+288,border)
                self.assertEqual(top+512,bottom)
                for pos in (top,bottom):
                    before[pos-16:pos] = bytes(range(16))
                (folder/"reward-before.bin").write_bytes(before)
                after = before.copy()
                after[top:top+160] = masks[6]
                after[bottom:bottom+160] = masks[7]
                out = folder/"reward-after.bin"
                out.write_bytes(after)
                w.verify_transfer(folder,folder,"gold",count)
                for pos in (top-1,bottom-1,border,512+border):
                    with self.assertRaises(ValueError):
                        corrupted = after.copy()
                        corrupted[pos] ^= 1
                        out.write_bytes(corrupted)
                        w.verify_transfer(folder,folder,"gold",count)
        for count in (0,6):
            with self.assertRaises(ValueError):
                w.placements("gold",count)
