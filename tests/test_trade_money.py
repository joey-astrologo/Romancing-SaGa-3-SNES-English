import unittest
from tools import impatiens as a


class Amounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.m.trial()
        cls.parent=a.base.read()

    def test_parent(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        for lo,hi in ((0x43c34,0x43c9a),(0x43d47,0x43dc8),(0x47320,0x47352),
                      (0x45b87,0x45c0e),(0x45d2e,0x45e90),(0x3d7800,0x3d9800)):
            self.assertEqual(self.parent[lo:hi],self.cart[lo:hi])

    def test_amounts(self):
        results=a.verify(self.cart)
        self.assertEqual(results['wide']+results['normal'],18)

    def test_reject_early_bid(self):
        folder=a.f.ROOT
        before=a.r.read_trace(folder/a.base.SHA[:8]/'normal')
        after=a.r.read_trace(folder/a.SHA[:8]/'normal')
        wrong=[(i,k,s.replace('00141688','00151516') if i==2040 else s) for i,k,s in after]
        with self.assertRaisesRegex(ValueError,'Bid, balance'):
            a.compare(before,wrong,False)

    def test_masks(self):
        for start,offset in [(0,0x6c7720),(4,0x6c80c0)]:
            for i,char in enumerate('0123456789,'):
                for shift in range(4):
                    ptr=offset+i*128+shift*32
                    raw=self.cart[ptr:ptr+32]
                    points={(x,y) for x in range(16) for y in range(16)
                            if raw[y//8*16+x//8*8+y%8] & (128>>(x%8))}
                    ink,_=a.f.latin.letter(char,a.f.batch.FONT)
                    self.assertEqual(points,{(x+1+start+shift,y) for x,y in ink})

    def test_labels(self):
        for i,text in a.m.LABELS.items():
            pos=0x6c6240+2*i
            ptr=0x6c0000+int.from_bytes(self.cart[pos:pos+2],'little')
            data=a.f.encoded(text)
            self.assertEqual(self.cart[ptr:ptr+len(data)],data)
        self.assertLessEqual(a.f.batch.width(a.m.LABELS[313])-1,32)
        self.assertLessEqual(a.f.batch.width(a.m.LABELS[314])-1,56)
