import unittest
from tools import scilla as s


class LiveArmy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=s.calls.trial()

    def test_parent_and_controls(self):
        self.assertEqual(self.cart,s.read())
        self.assertEqual(self.cart[0x3d5200:0x3dda00],s.base.read()[0x3d5200:0x3dda00])
        self.assertEqual(set(s.calls.LINES)&set(s.calls.src.LOCAL),{237})

    def test_live_names(self):
        evidence=s.verify(self.cart)
        self.assertEqual(evidence['live'],171)
        self.assertEqual(sum(evidence['samples'].values()),5983)
        self.assertEqual(sum(evidence['earlier']),21283)

    def test_layout_and_dma(self):
        calls=s.calls
        names=calls.names(self.cart)
        for i,slots in names.items():
            for name in slots.values():
                points=calls.label(i,name)
                left=min(x for x,y in points)
                right=max(x for x,y in points)
                if i==67:
                    self.assertLessEqual(abs(left+right-255),1)
                else:
                    self.assertEqual(left,66)
                self.assertLess(right,184)
                if i!=192:
                    mark={x for x,y in calls.t.a.ink('?'if i==237 else '!')}
                    start=right-max(mark)+min(mark)
                    self.assertEqual(start-max(x for x,y in points if x<start)-1,3)
        for (i,slot),jobs in calls.plans(self.cart):
            for pc,y,x,tile,n,mask,short in jobs:
                self.assertEqual(len(mask),32*n)
                self.assertLessEqual(x+n,25)
                self.assertLessEqual(n,2 if short else 3)
                if slot is None:
                    def word(at):
                        return int.from_bytes(self.cart[at:at+2],'little')
                    page,lo=divmod(pc-calls.src.DATA,256)
                    entry=word(0x650000+word(0x651200+page*2)+lo*2)
                    self.assertTrue(0xb000<=entry<0xbf00)
                    pos=0x560000+2*(0xffff-entry)-0x8200
                    addr=word(pos+6)
                    self.assertEqual(self.cart[pos:pos+16],calls.renderer.describe(y,x,tile,n,addr,short))
                    self.assertEqual(self.cart[0x510000+addr:0x510000+addr+32*n],mask)
