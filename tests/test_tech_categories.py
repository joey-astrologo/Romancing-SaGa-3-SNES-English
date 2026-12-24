"""Category source order, tile maps, menu guard and replay invariants."""
from contextlib import closing
import sqlite3
import struct
import unittest

from PIL import Image
from tools import roster, tech_categories as t


class TechCategories(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = roster.build()[1]
        cls.image = t.apply(cls.base)

    def test_remaster_order(self):
        with closing(sqlite3.connect((t.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            system = dict(db.execute("SELECT id,en FROM strings WHERE category='system' AND id BETWEEN 575 AND 584"))
        self.assertEqual(tuple(system[i].removesuffix(" Skill") for i in
                               (575,576,577,578,580,579,581,582,583,584)),t.LABELS)

    def test_placements_and_guard(self):
        self.assertEqual(t.r.sha(self.image),"6c0fbe3ee8d4293d96393b7a238ad367368047b6c612f48fc81d2ff74a357b7d")
        spans = t.edits(self.base)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        for start,end in ((0x52D00,0x52E00),(0x5341E,0x53440),(0x54360,0x543BD)):
            self.assertEqual(self.image[start:end],self.base[start:end])
        self.assertEqual(self.image[t.CODE:t.CODE+13],bytes.fromhex("a9 01 8f 0b 42 00 a5 00 f0 03 a9 01 60"))
        for pos,_ in spans:
            altered = bytearray(self.base)
            altered[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                t.edits(altered)

    def test_decode_each_map_word_and_tile(self):
        data,rows,forget = t.pack()
        self.assertEqual(len(data),27*64)
        self.assertEqual(data[1::2],bytes(len(data)//2))
        offset = 0
        for i,text in enumerate(t.LABELS):
            if i==9:
                self.assertEqual(rows[offset],255)
                offset += 1
                self.assertEqual(t.MAP+offset,forget)
            x,y,count = rows[offset:offset+3]
            self.assertEqual((x,y),(18,2*i+2))
            self.assertLessEqual(count,4)
            offset += 3
            points = set()
            for j in range(count):
                tile = struct.unpack_from("<H",rows,offset)[0]
                offset += 2
                pos = tile*16+0x4000-t.VRAM
                self.assertTrue(0<=pos<=len(data)-64)
                for x in range(16):
                    for y in range(16):
                        if data[pos+32*(y//8)+16*(x//8)+2*(y%8)]&(128>>(x%8)):
                            points.add((x+16*j,y))
            self.assertEqual(points,t.latin.compose(text,t.batch.FONT)[0])
        self.assertEqual(rows[offset:],b"\xff")

    def test_vram_requires_no_unrelated_changes(self):
        before = bytes(0xC000-t.VRAM)
        after = bytearray(before)
        data = t.pack()[0]
        after[:len(data)] = data
        t.verify_vram(before,after,False)
        for i in (0,len(data),0x9800-t.VRAM,-1):
            after[i] ^= 1
            with self.assertRaisesRegex(ValueError,"tilemap"):
                t.verify_vram(before,after,False)
            after[i] ^= 1
        with self.assertRaisesRegex(ValueError,"tilemap"):
            t.verify_vram(before,after,True)

    def test_pixels_cursor_and_cancel(self):
        control = Image.new("RGB",(512,448),"white")
        image = control.copy()
        for i,label in enumerate(t.LABELS):
            for x,y in t.latin.compose(label,t.batch.FONT)[0]:
                for j in (0,1):
                    image.putpixel((x+320,30+i*32+y*2+j),(0,0,255) if i==9 else (8,8,8))
        t.verify_screen(control,image,14096)
        with self.assertRaisesRegex(ValueError,"cursor"):
            t.verify_screen(control,image,13706)
        image.putpixel((320,30),(8,8,8))
        with self.assertRaisesRegex(ValueError,"pixels"):
            t.verify_screen(control,image,14096)
        self.assertIn("14186 000000 00 0F116EFF",t.trace())
        self.assertIn("14456 000000 00 0F6EFFFF",t.trace())
