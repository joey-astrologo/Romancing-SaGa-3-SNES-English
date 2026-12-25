"""Regression checks for the English bedroom and Funds combination."""
from unittest import TestCase, skipUnless

from tools import fennel_wallet as w


class FennelWallet(TestCase):

    def test_vertical_blank(self):
        self.assertEqual(w._shift((1,225,1234,12),(1,226,10,12)),(1,140))
        self.assertEqual(w._shift((1,226,10,12),(1,225,1234,12)),(-1,-140))
        self.assertEqual(w._shift((2,40,5,3),(2,40,5,3)),(0,0))
        for altered in ((2,225,40,12),(1,225,40,11),(1,227,10,12),(1,224,100,12)):
            with self.subTest(altered=altered),self.assertRaises(ValueError):
                w._shift((1,225,1234,12),altered)
        with self.assertRaises(ValueError):
            w._shift((1,40,5,3),(1,40,6,3))

    @skipUnless((w.STORY/'7896.vram').is_file(),'requires private Funds control')
    def test_exact_regions(self):
        text=(w.STORY/'7896.vram').read_bytes()
        old=(w.DILL/'7896.vram').read_bytes()
        expected=w._vram(old,text,True,36)
        self.assertEqual(text,expected)
        self.assertEqual(sum(x!=y for x,y in zip(old,text)),3217+261+14)
        for pos in (0x2a20,0x6ec0,0x7000,0x7fff):
            damaged=bytearray(old)
            damaged[pos]^=1
            with self.subTest(position=pos),self.assertRaises(ValueError):
                w._vram(damaged,text,True,36)
        for pos in (0x6fff,0x7000):
            damaged=bytearray(text)
            damaged[pos]^=1
            with self.subTest(position=pos),self.assertRaises(ValueError):
                w._vram(old,damaged,True,36)

    @skipUnless((w.STORY/'7896.vram').is_file(),'requires private Funds control')
    def test_unchanged_wallet_and_maps(self):
        text=(w.STORY/'7896.vram').read_bytes()
        for start in w.STARTS:
            for offset in w.OFFSETS:
                name=f'{start+offset}.vram'
                old=(w.DILL/name).read_bytes()
                out=w._vram(old,text,start==w.STARTS[0],offset)
                self.assertEqual(out,(w.STORY/name).read_bytes())
                for tile in w.digits.CELLS:
                    cell=slice(16*tile,16*tile+64)
                    self.assertEqual(out[cell],old[cell])
                self.assertEqual(out[0x8000:],old[0x8000:])
                self.assertEqual(out[0x6ec0:0x7000]!=old[0x6ec0:0x7000],
                                 start==w.STARTS[0] and offset!=210)

    @skipUnless((w.AFTER/'11430.png').is_file(),'requires private Fennel Funds trial')
    def test_joined(self):
        original=w.digits.expected
        result=w.verify()
        self.assertIs(w.digits.expected,original)
        self.assertEqual((result['snapshots'],result['forest'],result['room_phases']),(90,8,14))
        self.assertEqual(result['clocks'],[-160,-436,-436,-436,-308,-222,-160,-4,-22,250,168,-436,-436,250,78])
