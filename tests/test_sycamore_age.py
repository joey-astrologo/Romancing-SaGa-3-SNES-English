"""Roster spacing and setup controls on the compact Funds trial."""
import unittest
from tools import sycamore_age as t


class Guard(unittest.TestCase):
    def test_rejects_wrong_version(self):
        with self.assertRaisesRegex(ValueError,'Funds'):
            t.edits(b'')


@unittest.skipUnless(t.funds.CART.exists(),'Requires Sycamore guard')
class Age(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.cart()
        cls.image=t.apply(cls.base)

    def test_spans(self):
        self.assertEqual([(x,len(b)) for x,b in t.edits(self.base)],
                         [(0x590cc,8),(0x59190,8),(0x26e1b6,2),(0x26e1bd,6),(0x5c2b00,321),(0x5c2d00,1024)])
        self.assertEqual(self.image[0x59070:0x590cc],self.base[0x59070:0x590cc])
        self.assertEqual(self.image[0x3e961c:0x3e963c],self.base[0x3e961c:0x3e963c])
        self.assertEqual(t.r.sha(self.image),t.SHA)

    def test_each_hero(self):
        for k,n in enumerate(t.ages.AGES):
            start=0x5c2d00+t.grove.prompt.ACTORS[k]*128
            payload=self.image[start:start+128]
            self.assertFalse(any(payload[:16]+payload[122:]+payload[1::2]))
            points={(x,y) for x in range(32) for y in range(16)
                    if payload[64*(x//16)+16*((x//8)%2)+32*(y//8)+2*(y%8)]&(128>>(x%8))}
            self.assertEqual(points,t.ages.layout(self.base,n))
            self.assertEqual(self.image[t.ages.MASKS[n]:t.ages.MASKS[n]+30],t.ages.mask(self.base,n))

    @unittest.skipUnless((t.ROOT/'trial/abc/core.json').exists(),'Requires both emulator recordings')
    def test_recordings(self):
        self.assertEqual(t.verify(t.ROOT,self.base,self.image),{'shots':63,'snapshots':45,'routes':11})
