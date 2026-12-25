"""Guarded F01 rendering and field replays."""
import unittest
from tools import sycamore_digits as t


class Guards(unittest.TestCase):
    def test_inputs(self):
        with self.assertRaisesRegex(ValueError,'Sycamore'):
            t.edits(b'')
        for value in (-1,10001):
            with self.assertRaisesRegex(ValueError,'wallet'):
                t.digits(b'',value)


@unittest.skipUnless(t.CART.exists(),'Requires Sycamore')
class Funds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=t.CART.read_bytes()
        cls.image=t.apply(cls.parent)

    def test_spans(self):
        self.assertEqual(t.r.sha(self.image),t.SHA)
        self.assertEqual([(pc,len(d)) for pc,d in t.edits(self.parent)],
                         [(0x53b22,6),(0x17f510,121),(0x5c1600,1243),(0x5c2000,2816)])
        for pos,stop in ((0x5db79,0x5db7f),(0x5c4000,0x5c6400),(0x5cba8,0x5cc70)):
            self.assertEqual(self.image[pos:stop],self.parent[pos:stop])
        with self.assertRaisesRegex(ValueError,'Sycamore'):
            t.apply(self.image)

    def test_all_places(self):
        # Independent reconstruction from the six shifts in the shop tile source.
        for n in (0,1,10,100,1000,10000,9999,1234,5678,9012,3456,7890,2345,6789,9876,5432,1098):
            out=bytearray(256)
            for i,c in enumerate(str(n).rjust(5)):
                if c==' ':
                    continue
                start=0x5c4000+(i+1)*0x600+32*(2+4*int(c))
                for k in (0,1):
                    col=(11+10*i)//8+k
                    for y in range(16):
                        pos=64*(col//2)+16*(col%2)+32*(y//8)+2*(y%8)
                        out[pos]|=self.image[start+k*32+2*y]
            self.assertEqual(bytes(out),t.digits(self.image,n))

    @unittest.skipUnless((t.ROOT/'saves/load/image.sha256').exists(),'Requires paired menu replays')
    def test_paired(self):
        result=t.verify(t.ROOT,self.parent,self.image)
        self.assertEqual(result['forest'],[0,0,0,None,0,0,0,0])
        self.assertEqual(result['snapshots'],90)
        self.assertLess(max(map(abs,result['clocks'])),1364)
