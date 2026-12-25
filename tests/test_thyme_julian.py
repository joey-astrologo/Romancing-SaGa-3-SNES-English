"""Julian's forest light and the following field redraw."""
from unittest import TestCase,skipUnless
from tools import thyme_julian as j


class Julian(TestCase):
    def test_offset(self):
        self.assertEqual(j.f.SLICES,j.SAMPLER)
        frame,pos=divmod(59795916,j.f.SIZE)
        self.assertEqual((frame+j.f.FIRST,pos-1302+0x2000),(25364,0x2496))

    def test_scanline(self):
        source=bytes(256*224*2)
        trial=bytearray(source)
        for x in j.LIGHT:
            trial[2*(5*256+x)]=1
        j.light(source,trial)
        for addr in (0,2*256*6,2*(256*5+24)):
            trial[addr]^=1
            with self.assertRaises(ValueError):
                j.light(source,trial)
            trial[addr]^=1

    @skipUnless((j.ROOT/"full/trial/ram.tsv").exists(),"requires two private Julian replays")
    def test_cold(self):
        control=j.t.b.FINAL/"routes/julian"
        trial=j.t.FINAL/"routes/julian"
        result=j.compare(control,trial,"states.z")
        self.assertEqual(result,dict(frame=25364,address=0x2496,bytes=4,cleared=25366,
                                     video=25301,light=23855,pixels=21))
        with self.assertRaises(ValueError):
            j.compare(control,trial,"dialogue.tsv")
        with self.assertRaises(ValueError):
            j.compare(trial,trial,"states.z")

    @skipUnless((j.ROOT/"full/trial/ram.tsv").exists(),"requires two private Julian replays")
    def test_clear_rejects_other_addresses(self):
        left=j.zlib.decompress((j.ROOT/"full/no_battle/states.z").read_bytes())
        right=bytearray(j.zlib.decompress((j.ROOT/"full/trial/states.z").read_bytes()))
        for i in (59795915,59795916,59795920,59795916+j.f.SIZE):
            right[i]^=1
            with self.assertRaises(ValueError):
                j.clear(left,right)
            right[i]^=1
