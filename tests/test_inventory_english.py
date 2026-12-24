"""Shared inventory tiles, fallback and cartridge boundaries."""
from contextlib import closing
import sqlite3
import struct
import unittest

from PIL import Image

from tools import batch, inventory_check as inv, inventory_english as demo, latin, regression as r, storage


class InventoryEnglish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.labels = demo.candidates(cls.rom)
        cls.image = demo.cartridge(cls.rom)

    def test_only_inventory_ranges_change(self):
        self.assertEqual(self.image[demo.CALL:demo.CALL+3],bytes.fromhex("20 00 fa"))
        complement,total = struct.unpack_from("<HH",self.image,0xFFDC)
        self.assertEqual(total,sum(self.image)&65535)
        self.assertEqual(total^complement,65535)
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            free = storage.runs(self.rom,storage.reserved(db,self.rom,{"spans":[]}))
        expected = bytearray(self.rom)
        expected[0xFFDC:0xFFE0] = self.image[0xFFDC:0xFFE0]
        end = 0
        changes = demo.edits(self.rom)
        self.assertEqual([(start,len(data)) for start,data in changes],[
            (0x4D000,12288),(0x5D768,3),(0x5FA00,138),(0x5FB00,256),(0x5FC00,544),(0x2EE000,7360)])
        for start,data in changes:
            self.assertGreaterEqual(start,end)
            end = start+len(data)
            if start!=demo.CALL:
                self.assertTrue(any(a<=start<end<=b for a,b in free))
            expected[start:end] = data
        self.assertEqual(bytes(expected),self.image)

    def test_shared_strip_storage(self):
        self.assertEqual(demo.storage(self.labels),dict(slots=241,distinct=230,strips=802,
                                                        raw_bytes=61696,indexed_bytes=20448))
        self.assertEqual(demo.pack(self.labels),demo.pack(dict(reversed(list(self.labels.items())))))

    def test_decode_all_241_names_from_cartridge(self):
        self.assertEqual(self.labels[86],"Dragon Scale Shield")
        table = self.image[demo.TABLE:demo.TABLE+256]
        self.assertEqual({slot for slot,i in enumerate(table) if i},set(self.labels))
        self.assertEqual(set(table),set(range(231)))
        used = set()
        for slot,text in self.labels.items():
            pointers = struct.unpack_from("<16H",self.image,demo.INDEX+32*(table[slot]-1))
            pixels = set()
            for i,pointer in enumerate(pointers):
                offset = 0x40000+2*pointer
                used.add(offset)
                for y,row in enumerate(self.image[offset:offset+16]):
                    pixels.update((8*i+x,y) for x in range(8) if row&(128>>x))
            self.assertEqual(pixels,{(x-1,y) for x,y in latin.compose(text,batch.FONT)[0]},slot)
        self.assertEqual(used,set(range(0x4D000,0x50000,16))|set(range(0x5FC00,0x5FE20,16)))

    def test_fallback_and_cursor(self):
        image = demo.cartridge(self.rom,{86:self.labels[86]})
        self.assertEqual(image[demo.TABLE+20],0)
        self.assertEqual(image[demo.TABLE+86],1)
        rows = list(inv.expected(self.rom,86,0x200,[0xC4D000,0xC5FC00]*8))
        self.assertEqual(rows[1],("bold","FD0530 C4D000 0200"))
        self.assertEqual(rows[2],("bold","FD0530 C5FC00 0210"))
        self.assertEqual(rows[-1],("bold","FD0530 C5FC08 03F0"))

    def test_sweep_covers_every_nonempty_slot(self):
        items = [slot for _,_,_,page,_ in inv.SWEEP.values() for slot in page]
        self.assertEqual(items,[*range(255),0])
        self.assertEqual(set(items)-self.labels.keys(),{64,147,167,172,194,238,*range(246,254)})

    def test_blue_label_rejects_wrong_palette(self):
        image = Image.new("RGB",(512,448),"white")
        for x,y in latin.compose(self.labels[224],batch.FONT)[0]:
            for dy in range(2):
                image.putpixel((320+x-1,46+2*y+dy),(8,8,8))
        with self.assertRaisesRegex(ValueError,"page28 lettering in row 0"):
            inv.verify_pane(image,self.rom,"page28",self.labels)

    def test_reject_wrong_image_unknown_slot_and_overflow(self):
        with self.assertRaisesRegex(ValueError,"Rev 1"):
            demo.cartridge(self.image,self.labels)
        for slot in (64,147,238,255,86):
            with self.assertRaisesRegex(ValueError,"Unexpected inventory slot"):
                demo.cartridge(self.rom,{slot:"Balm"})
        with self.assertRaisesRegex(ValueError,"name field"):
            demo.page("W"*30)
