"""Name-entry atlas, original keyboard compatibility and collision checks."""
import struct
import unittest

from tools import batch, latin, name_entry as trial, regression as r


class NameEntry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=r.rom_bytes()
        cls.image=trial.apply(cls.rom,cls.rom,proportional=False)

    def test_all_52_cells_and_no_legacy_marker(self):
        for page,letters in enumerate((trial.UPPER,trial.LOWER)):
            nav=trial.GRID+99*page
            start=trial.DATA+81*page
            stock=self.rom[nav:nav+99]
            old_keys={self.rom[start+i] for i in stock if i!=255}
            self.assertLess(max(old_keys),0xE6)
            active=[i for i in self.image[nav:nav+99] if i!=255]
            self.assertEqual(bytes(self.image[start+i] for i in active),trial.encode(letters))
        self.assertEqual(trial.encode("Zz"),bytes.fromhex("ff6a"))
        self.assertEqual(trial.encode("Abcdefgh"),bytes.fromhex("e652535455565758"))

    def test_both_glyph_scales_preserve_bold(self):
        for char in trial.UPPER+trial.LOWER:
            points,width=latin.letter(char,batch.FONT)
            code=trial.CODES[char]
            pointer=struct.unpack_from("<H",self.image,0x52B00+2*code)[0]
            for scale in (1,2):
                base=0x60000+pointer-(2-scale)*0x900
                bits={(x,y) for x in range(16) for y in range(16)
                      if self.image[base+y//8*128+x//8*8+y%8]&(128>>(x%8))}
                expected={((16-scale*(width-1))//2+x*scale+dx,y) for x,y in points for dx in range(scale)}
                self.assertEqual(bits,expected,char)

    def test_original_glyphs_defaults_and_checksum(self):
        for a,b in ((0x2C0000,0x2C8000),(0x3D1480,0x3D14C0)):
            self.assertEqual(self.image[a:b],self.rom[a:b])
        inverse,total=struct.unpack_from("<HH",self.image,0xFFDC)
        self.assertEqual(total,sum(self.image)&65535)
        self.assertEqual(inverse,total^65535)
        with self.assertRaisesRegex(ValueError,"Overlapping"):
            trial.apply(self.rom,self.image,proportional=False)

    def test_proportional_setup(self):
        with self.assertRaisesRegex(ValueError,"punctuation"):
            trial.apply(self.rom,self.rom)
        base=bytearray(self.rom)
        base[0x3CE59A:0x3CE59F]=bytes.fromhex("4A 02 50 9C 24")
        with self.assertRaisesRegex(ValueError,"Bold"):
            trial.apply(self.rom,base)
        for pos,payload in ((trial.cartridge.FINAL_WIDTHS,batch.WIDTHS),(trial.cartridge.TRIAL_MASKS,batch.MASKS)):
            base[pos:pos+len(payload)]=payload
        image=trial.apply(self.rom,base)
        expected={trial.CODES[ch]:batch.CODES[ch] for ch in trial.UPPER+trial.LOWER}
        for code in range(256):
            self.assertEqual(image[0x52D00+code],expected.get(code,255))
        self.assertEqual(image[0x3F2001:0x3F2006],bytes.fromhex("5C 00 A2 C6 EA"))
        self.assertEqual(image[0x6A200:0x6A384],trial.assemble("name_entry_vwf"))
        with self.assertRaisesRegex(ValueError,"Overlapping"):
            trial.apply(self.rom,image)
        base[0x3F282C]=0xEA
        with self.assertRaisesRegex(ValueError,"call or return"):
            trial.apply(self.rom,base)

    def test_width_and_last_outline(self):
        for name,width in (("Abcdefgh",50),("Iiiiiiii",27),("W"*8,73),("I"*8,41),("A"*8,65)):
            with self.subTest(name=name):
                self.assertEqual(latin.compose(name,batch.FONT)[1],width)
                self.assertEqual(len(trial.masks(name)),64*((width+15)//16))
        tail=trial.masks("A"*8)[-64:]
        self.assertEqual(set(tail[0::2]),{0,128})
        self.assertFalse(any(tail[1::2]))
