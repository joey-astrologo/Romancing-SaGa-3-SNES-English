"""Category heading storage, call site and exact screen masks."""
import struct
import unittest
from PIL import Image
from tools import tech_heading as t


class TechniqueHeadings(unittest.TestCase):
    def setUp(self):
        self.rom=bytearray(b"\xff"*0x400000)
        self.rom[0x54629:0x5462E]=bytes.fromhex("e2 20 20 03 de")
        data=t.categories.pack()[0]
        self.rom[t.categories.DATA:t.categories.DATA+len(data)]=data

    def test_nine_existing_atlas_rows(self):
        edits=t.edits(self.rom)
        self.assertEqual(edits[0],(0x54629,bytes.fromhex("22 00 07 eb ea")))
        self.assertEqual(len(t.trace()),36)
        pos=0
        for i,count in enumerate((3,4,2,2,4,2,2,3,2)):
            self.assertEqual(struct.unpack_from("<HH",edits[2][1],i*4),(pos,count*64))
            pos+=count*64
        self.assertEqual(pos,1536)
        self.assertEqual(len(edits[2][1]),36)

    def test_guards(self):
        for pos in (0x54629,t.categories.DATA,0x2B0700,0x2B0750):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                rom=self.rom.copy()
                rom[pos]^=1
                t.edits(rom)

    def test_exact_ink_and_surroundings(self):
        a=Image.new("RGB",(512,448),"white")
        b=a.copy()
        for x,y in t.categories.latin.compose("Bow",t.categories.batch.FONT)[0]:
            for j in (0,1):
                b.putpixel((320+x,46+2*y+j),(8,8,8))
        t.verify_screen(a,b,"Bow")
        with self.assertRaises(ValueError):
            t.verify_screen(a,b,"Club")
        b.putpixel((318,50),(8,8,8))
        with self.assertRaises(ValueError):
            t.verify_screen(a,b,"Bow")
