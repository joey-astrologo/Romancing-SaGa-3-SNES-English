"""The first English cartridge must draw its own tiles and retain the room logic."""
from contextlib import closing
import sqlite3
import struct
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import cartridge as cart, font, regression as reg, relocation, room


class EnglishCartridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,_,cls.original = reg.verify_db(reg.rom_bytes())
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.lines = font.english(db)
        cls.image, cls.records, cls.report = cart.build(cls.rom,cls.original,cls.lines)

    def test_reproducible_patch_and_stock_ranges(self):
        self.assertEqual(reg.sha(self.image),"cdb85bfa3b9b3f8acc8f7c01a1ffc590d126cb88c582d72ff494d74286529f68")
        self.assertEqual(self.report["stock_ranges"],3072)
        self.assertEqual(self.report["changed_bytes"],1874)
        self.assertEqual(struct.unpack_from("<HH",self.image,0xFFDC),(0x4C2A,0xB3D5))
        self.assertEqual(sum(self.image)&65535,0xB3D5)
        restored=bytearray(self.image)
        for start,length in ((0x1B86,4),(0xFFDC,4),(0x3A5800,34),(0x3A5840,151),
                             (0x3A58E0,201),(0x3A59E0,23),(0x3A5A00,1472),(0x3F1FF7,5)):
            restored[start:start+length]=self.rom[start:start+length]
        self.assertEqual(restored,self.rom)
        self.assertEqual(self.image[0x3F1FF7:0x3F1FFC],bytes.fromhex("5C E0 58 FA EA"))

    def test_controls_and_both_target_formats(self):
        self.assertEqual(len(self.records),24)
        for (p,size,ins),(q,length,new) in zip(self.original,self.records):
            if ins.op != "speech":
                self.assertEqual(ins,new)
                self.assertEqual(self.image[q:q+length],self.rom[p:p+size])
        self.assertEqual(self.image[0x3A587F:0x3A5885],bytes.fromhex("2B 01 2C 24 25 26"))
        self.assertEqual(self.image[0x3A58A9:0x3A58AB],bytes.fromhex("24 26"))
        self.assertEqual(self.image[0x3A58D0:0x3A58D7],bytes.fromhex("27 2A 2F 04 0D 2E 2E"))
        for story,actor,index,exit_step in (
            (1,10,None,("transfer","FA5845 842")), (2,10,None,("inline","FA584C")),
            (3,12,None,("inline","FA5853")), (2,12,0,("transfer","FA58D3 40D")),
            (2,12,1,("inline","FA58D5"))):
            steps=list(room.visit(self.image,self.records,story,actor,index))
            self.assertIn(exit_step,steps)
            self.assertEqual([v for k,v in steps if k=="screen"],
                             [] if index is None else ["prompt","options"])

    def test_rom_masks_and_widths_reproduce_every_ink_and_outline_pixel(self):
        # Decode only the cartridge data, including letters spanning two blocks.
        for row,(start,n,record) in enumerate(r for r in self.records if r[2].op=="latin"):
            pc=start
            pixels=set()
            outline=set()
            for block in range(8):
                x=block*16-(self.image[pc]-0x50)
                pc+=1
                while self.image[pc]>=0x80:
                    index=self.image[pc]-0x80
                    self.assertLess(index,23)
                    for y in range(16):
                        offset=cart.LETTERS+64*index+4*y
                        mask,ink=struct.unpack_from("<HH",self.image,offset)
                        for bit in range(16):
                            if (x+bit)//16==block:
                                if mask & (0x8000>>bit): outline.add((x+bit,y))
                                if ink & (0x8000>>bit): pixels.add((x+bit,y))
                    x+=self.image[cart.WIDTHS+index]
                    pc+=1
            expected={(x+dx,y+dy) for x,y in pixels for dx,dy in ((0,0),(0,-1),(0,1),(-1,0),(1,0))}
            self.assertEqual(outline,expected)
            self.assertEqual(font.tiles(pixels,8),self.lines[row][2])

    def test_invalid_text_and_overlap_rejected(self):
        for text in ("W"*15,"","漢"):
            with self.assertRaises(ValueError):
                list(cart.encode(text))
        with patch.object(cart,"assemble",return_value=bytes(257)):
            with self.assertRaisesRegex(ValueError,"overlap"):
                cart.build(self.rom,self.original,self.lines)
        bad=bytearray(self.image)
        bad[cart.LETTERS]^=1
        with self.assertRaisesRegex(ValueError,"pristine"):
            cart.build(bad,self.original,self.lines)

    def test_preview_and_accidental_rendering_on_early_exit_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/"english.tsv").write_text("1234\n")
            with self.assertRaisesRegex(ValueError,"font reads"):
                cart.verify_render(folder,self.records,self.lines,"blocked-story")
            (folder/"latin.bin").touch()
            with self.assertRaisesRegex(ValueError,"Preview"):
                cart.verify_render(folder,self.records,self.lines,"wait")

    def test_timing_and_selector_evidence(self):
        reference=[(9009,"event","401 FB 08B4 08FA"),(9152,"fetch","FB08DC"),
                   (9182,"fetch","FB08DD"),(9202,"menu","08F3 0 2"),(9275,"choice","08F5 1 2")]
        trial=[(9009,"selector","401"),(9009,"event","401 FA 5840 58D7"),
               (9152,"fetch","FA5881"),(9182,"fetch","FA5882"),
               (9203,"menu","58D0 0 2"),(9275,"choice","58D2 1 2")]
        cart.compare_traces(reference,trial)
        self.assertEqual(cart.verify_selector(trial),trial[1:])
        with self.assertRaises(ValueError):
            cart.verify_selector(trial[1:])
        for i in range(2,len(trial)):
            bad=trial.copy()
            f,k,v=bad[i]
            bad[i]=(f-1,k,v)
            with self.assertRaises(ValueError):
                cart.compare_traces(reference,bad)
