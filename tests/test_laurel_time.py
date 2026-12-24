"""Save/load preview positions, verified on deterministic save files and native screens."""
import unittest
from tools import laurel_time as t


class SaveBoundaries(unittest.TestCase):
    def test_guard(self):
        with self.assertRaises(ValueError):
            t.edits(b'')
        for invalid in (-1,100):
            with self.assertRaises(ValueError):
                t._clock(b'',invalid)

    def test_video(self):
        original=bytes(65536)
        self.assertFalse(t._vram(original,original))
        for offset in (0x2540,0x2fff,0xb800+5*64+52,0xb800+13*64+14):
            buf=bytearray(original)
            buf[offset]=1
            self.assertTrue(t._vram(original,buf))
        for offset in (0x253f,0x3000,0xb800+5*64+12,0xb800+5*64+50,0xb800+11*64+50,0xb800+13*64+12):
            buf=bytearray(original)
            buf[offset]=1
            with self.assertRaises(ValueError):
                t._vram(original,buf)


@unittest.skipUnless(t.CART.exists(),'Corrected Laurel required')
class LaurelTime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.CART.read_bytes()
        cls.image=t.apply(cls.base)

    def test_hooks(self):
        self.assertEqual(t.r.sha(self.image),t.SHA)
        self.assertEqual([(pc,len(raw)) for pc,raw in t.edits(self.base)],
                         [(0x57f91,4),(0x582b7,5),(0x582cd,5),(0x58416,6),(0x5ce12,3),
                          (0x5ce36,6),(0x5ce66,5),(0x5ce82,5),(0x5df000,316)])
        self.assertEqual(self.image[0x5f4af:0x5f4b3],self.base[0x5f4af:0x5f4b3])
        with self.assertRaises(ValueError):
            t.edits(self.image)

    def test_spacing(self):
        for n in range(100):
            hr=t._clock(self.image,n)
            mn=t._clock(self.image,n,True)
            self.assertTrue(hr and mn)
            self.assertEqual(hr,mn if n>=10 else {(x+16,y) for x,y in mn})
            if n>=10:
                self.assertEqual(hr,{(x-10,y) for x,y in t._clock(self.image,n//10)}
                                 |t._clock(self.image,n%10))
        for n in range(1000):
            table=self.image[0x5f0000+64*n:0x5f0040+64*n]
            self.assertEqual(t.party_digits.tiles(self.image,n),table)
            if n<128:
                self.assertEqual(self.image[0x5e8000+64*n:0x5e8040+64*n],table)

    @unittest.skipUnless((t.ROOT/'fixed/abc-load/core.json').exists(),'Paired save recordings required')
    def test_pair(self):
        stats=t.verify(t.ROOT,self.base,self.image)
        self.assertEqual(stats['snes9x'],48)
        for k in t.MODES:
            self.assertEqual(stats[k],dict(states=2401,calls=1022,frames=418,changed=367,blank=4730))


if __name__=='__main__':
    unittest.main()
