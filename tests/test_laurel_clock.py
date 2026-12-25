"""Regression checks for optional two-digit minutes and Japanese file fallback."""
import unittest
from tools import laurel_clock as c


class Guards(unittest.TestCase):
    def test_wrong_source(self):
        with self.assertRaises(ValueError):
            c.edits(b'')
        with self.assertRaises(ValueError):
            c._legacy(bytes(8192),bytes(8192))


@unittest.skipUnless(c.time.CART.exists(),'Requires corrected Laurel')
class Clock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original,cls.a,cls.b=c.images()

    def test_guarded_edits(self):
        self.assertEqual(c.r.sha(self.b),c.SHA)
        self.assertEqual([(pc,len(raw)) for pc,raw in c.edits(self.a)],
                         [(0x5df070,14),(0x5df121,36),(0x5df160,64)])
        self.assertEqual(self.b[0x50000:0x60000],self.a[0x50000:0x60000])
        for wrong in (self.original,self.b):
            with self.assertRaises(ValueError):
                c.edits(wrong)

    def test_native_glyphs(self):
        first=c.time.levels.digits.digits.glyph(self.a,0)
        for n in range(60):
            a=c._minute(self.a,n,False)
            b=c._minute(self.b,n,True)
            if n<10:
                self.assertEqual(b,{(x+16,y) for x,y in a}|{(x+8,y) for x,y in first})
            else:
                self.assertEqual(a,b)

    @unittest.skipUnless((c.ROOT/'B/wide/image.sha256').exists(),'Requires clock captures')
    def test_clocks(self):
        self.assertEqual(c._captured(c.ROOT,c.time.ROOT,self.b),
                         dict(states=2401,calls=2713,video=418,blank=4730))

    @unittest.skipUnless((c.ROOT/'snes9x/B/resave/final.srm').exists(),'Requires Japanese files')
    def test_legacy_bytes(self):
        path=c.ROOT/'snes9x/B/resave'
        seed=(path/'initial.srm').read_bytes()
        final=(path/'final.srm').read_bytes()
        c._legacy(seed,final)
        for n in (1,250,257,2980,2987,5462):
            altered=bytearray(final)
            altered[n]^=1
            with self.assertRaises(ValueError):
                c._legacy(seed,altered)

    @unittest.skipUnless(all((c.ROOT/k/'B/read/core.json').exists() for k in c.r.LIBRETRO),
                         'Requires three-core save recordings')
    def test_three_cores(self):
        self.assertEqual(c.verify(c.ROOT)['cores'],dict.fromkeys(c.r.LIBRETRO,46))


if __name__=='__main__':
    unittest.main()
