"""Verify the independent spoken and menu versions of Tomahawk."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from PIL import Image

from tools import command_preview, tomahawk as t


class Tomahawk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.commands = command_preview.builds()[1][1]
        cls.trial = t.apply(cls.commands)

    def test_reviewed_source_and_frozen_commands(self):
        with closing(sqlite3.connect((t.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            t.ability.verify_db(db)
        self.assertEqual(t.r.sha(self.commands),t.COMMANDS)
        self.assertEqual(t.r.sha(self.trial),"a49da41da511e41134d87bf4f85f9ce8c5fb97f550d06627387b6d359acef6ce")
        self.assertEqual(self.trial[0x3D27C0:0x3D7800],self.commands[0x3D27C0:0x3D7800])
        self.assertEqual(sum(self.trial)&65535,int.from_bytes(self.trial[0xFFDE:0xFFE0],"little"))

    def test_guards(self):
        for pos,reason in ((0x2CC1A,"call"),(0x5D7A3,"call"),(0x5DDA0,"call"),
                           (0x3D29F0,"glyph"),(0x3E94FB,"layout"),(0x3D64F4,"layout"),
                           (t.shop_prompts.CODE,"reader"),(t.MENU,"occupied"),(t.CELLS,"occupied"),
                           (t.SPEECH,"occupied"),(t.TILES,"occupied")):
            with self.subTest(offset=pos):
                image = bytearray(self.commands)
                image[pos] ^= 1
                with self.assertRaisesRegex(ValueError,reason):
                    t.edits(image)

    def test_original_bubble_colors_and_position(self):
        raw = t.speech()
        self.assertEqual(len(raw),320)
        seen = set()
        for x in range(80):
            for y in range(16):
                pos = y//8*160+x//8*16+y%8*2
                self.assertEqual(raw[pos]^raw[pos+1],255)
                if raw[pos]&(128>>(x%8)):
                    seen.add((x,y))
        self.assertEqual(seen,{(x+15,y) for x,y in t.latin.compose(t.LABEL,t.batch.FONT)[0]})
        self.assertEqual(len(seen),269)

    def test_three_cell_ranges_and_font(self):
        packed = t.cells()
        self.assertEqual(len(packed),952)
        for start,n,text,width in ((0,11,t.HELP[0],141),(11,7,t.HELP[1],91),(18,10,t.LABEL,55)):
            seen = set()
            for i in range(n):
                offset = 2*(start+i)
                ptr = int.from_bytes(packed[offset:offset+2],"little")-0xAE00
                self.assertEqual(ptr,56+32*(start+i))
                for y in range(16):
                    for x in range(16):
                        pos = ptr+16*(y//8)+8*(x//8)+y%8
                        if packed[pos]&(128>>(x%8)):
                            seen.add((16*i+x,y))
            self.assertEqual((seen,width),t.latin.compose(text,t.batch.FONT))

    def test_external_pixels_and_ink_damage(self):
        control = Image.new("RGB",(256,224),"white")
        trial = control.copy()
        for x,y in t.latin.compose(t.LABEL,t.batch.FONT)[0]:
            trial.putpixel((151+x,119+y),(24,24,24))
        self.assertEqual(t.compare(control,trial,"call"),[269])
        trial.putpixel((219,124),(24,24,24))
        with self.assertRaisesRegex(ValueError,"outside"):
            t.compare(control,trial,"call")
        trial.putpixel((136,121),(24,24,24))
        with self.assertRaisesRegex(ValueError,"spoken"):
            t.compare(control,trial,"call")

    def test_reject_writes_to_other_menu_plane_or_bubble_neighbors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bubble = bytearray(2048)
            (root/"bubble-before.bin").write_bytes(bubble)
            data = t.speech()
            bubble[0x110:0x1B0] = data[:160]
            bubble[0x310:0x3B0] = data[160:]
            (root/"bubble-after.bin").write_bytes(bubble)
            for key,start,n,text in (("name",0,10,t.LABEL),("first",0,11,t.HELP[0]),
                                     ("second",0x2C0,7,t.HELP[1])):
                raw = bytearray([171])*1152
                (root/f"{key}-before.bin").write_bytes(raw)
                raw[start:start+n*64:2] = t.shop_prompts.cell_data(text,n,1)
                (root/f"{key}-after.bin").write_bytes(raw)
            t.verify_buffers(root)
            for key,pos in (("bubble",0x1B0),("name",1),("first",0x2C0),("second",0x2C1)):
                file = root/f"{key}-after.bin"
                data = bytearray(file.read_bytes())
                data[pos] ^= 1
                file.write_bytes(data)
                with self.assertRaisesRegex(ValueError,"adjacent"):
                    t.verify_buffers(root)
                data[pos] ^= 1
                file.write_bytes(data)

    def test_help_menu_both_palette_shades(self):
        control = Image.new("RGB",(512,448),"white")
        trial = control.copy()
        for x0,y0,text in ((48,110,t.LABEL),(272,350,t.HELP[0]),(272,382,t.HELP[1])):
            for x,y in t.latin.compose(text,t.batch.FONT)[0]:
                for dy in range(2):
                    color = (255,0,0) if text==t.LABEL else (8,8,8+124*dy)
                    trial.putpixel((x0+x,y0+2*y+dy),color)
        self.assertEqual(t.compare(control,trial,"technique"),[538,1150,852])
        trial.putpixel((272,382),(8,8,8))
        with self.assertRaisesRegex(ValueError,"Bold"):
            t.compare(control,trial,"technique")
