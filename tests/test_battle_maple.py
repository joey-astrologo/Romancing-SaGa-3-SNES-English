"""Check the Doppelslasher frame, tile records, fallbacks and live verification."""
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from tools import battle_maple as b, cedar_build


class MapleSpeech(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = cedar_build.build()[1]
        cls.image = b.apply(cls.base)

    def test_hooks_and_frame_calls(self):
        self.assertEqual(b.r.sha(self.image),"9ae5992fee05b0a77e38e1d088afeb38334d18b1b0d6a1fec118bee6cbfbc202")
        spans = b.edits(self.base)
        self.assertEqual([(p,len(d)) for p,d in spans],[(0x2CBFF,4),(0x2CC1A,4),(0x2CD06,4),
                                                       (0x19FAD0,110),(0x19FEC0,320),(0x2A0F80,128)])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))
        self.assertEqual(self.image[0x3E0000:0x3F0000],self.base[0x3E0000:0x3F0000])
        self.assertEqual(self.image[0x2CC1E:0x2CC3E],self.base[0x2CC1E:0x2CC3E])
        wrapper = self.image[0x19FAD0:0x19FB40]
        self.assertIn(bytes.fromhex("f4 0f a5 f4 12 a7 f4 86 a6 5c 33 a6 fe"),wrapper)
        self.assertIn(bytes.fromhex("f4 0f a5 5c af a7 fe"),wrapper)
        self.assertIn(bytes.fromhex("5c d0 a4 fe"),wrapper)
        code = self.image[0x2A0F80:0x2A1000]
        for fallback in ("5c 40 e5 d9","5c 85 b5 fe"):
            self.assertIn(bytes.fromhex(fallback),code)
        self.assertIn(bytes.fromhex("a5 9e c9 3d 15"),code)
        self.assertIn(bytes.fromhex("ad 4e 16 c9 0f 18"),code)

    def test_guarded_sites_and_storage(self):
        for pos in (0x3D28CE,0x3EA510,0x3EA687,0x3EA7AF,0x2CD36,0x2BF98,*(p for p,_ in b.edits(self.base))):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                damaged = bytearray(self.base)
                damaged[pos] ^= 1
                b.edits(damaged)

    def test_ink_and_background(self):
        ink,width = b.latin.compose(b.SKILL,b.batch.FONT)
        self.assertEqual((len(ink),width),(380,74))
        record = self.image[0x19FEC0:0x1A0000]
        for x in range(80):
            for y in range(16):
                pos = 160*(y//8)+16*(x//8)+2*(y%8)
                value = sum(((record[pos+i]>>(7-x%8))&1)<<i for i in (0,1))
                self.assertEqual(value,1 if (x-3,y) in ink else 2)

    def test_reject_modified_neighbors(self):
        row = bytes(224)+bytes.fromhex("05 07")*8+bytes.fromhex("00 ff")*88+bytes.fromhex("a0 e0")*8+bytes(80)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"speech-input.bin").write_bytes(row*2)
            expected = bytearray(row*2)
            expected[240:400] = self.image[0x19FEC0:0x19FF60]
            expected[752:912] = self.image[0x19FF60:0x1A0000]
            output = folder/"speech-output.bin"
            output.write_bytes(expected)
            b.verify_buffers(folder)
            for pos in (0,239,240,399,400,751,752,911,912,1023):
                with self.subTest(pos=pos), self.assertRaises(ValueError):
                    damaged = expected.copy()
                    damaged[pos] ^= 1
                    output.write_bytes(damaged)
                    b.verify_buffers(folder)

    def test_speech_frame_and_unchanged_pixels(self):
        paper,ink = (123,107,90),(24,)*3
        control = Image.new("RGB",(256,224),paper)
        trial = control.copy()
        # Pin a single pixel of the upper corner and a shared background
        # pixel to ensure the verifier checks the entire screenshot.
        control.putpixel((136,98),(82,66,49))
        trial.putpixel((136,98),(82,66,49))
        trial.putpixel((122,98),(82,66,49))
        for y in (*range(106,113),114,115):
            control.putpixel((190,y),ink)
            trial.putpixel((204,y),ink)
        for x,y in b.latin.compose(b.SKILL,b.batch.FONT)[0]:
            trial.putpixel((123+x,103+y),ink)
        self.assertEqual(b.verify_speech(control,trial),380)
        for xy in ((122,98),(117,103),(124,104),(204,106),(207,118),(173,125),(16,16)):
            with self.subTest(xy=xy), self.assertRaises(ValueError):
                damaged = trial.copy()
                damaged.putpixel(xy,(255,0,0))
                b.verify_speech(control,damaged)
        with self.assertRaises(ValueError):
            b.verify_menu(control,control)
