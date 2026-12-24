"""Storage, cursor and name-field checks for Katarina's menu."""
import unittest
from unittest.mock import patch

from PIL import Image

from tools import inventory_check as inv, regression as r


class Inventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()

    def test_eight_cells_even_with_two_byte_glyphs(self):
        rows = list(inv.expected(self.rom,20,0x400))
        self.assertEqual(rows[0],("name","FD0320 08 0400"))
        self.assertEqual(len(rows),9)
        self.assertEqual([int(v.split()[1],16) for k,v in rows[1:]],[0,1,3,4,5,6,7,8])
        self.assertEqual(rows[-1],("cell","FD0320 0008 0050 05C0"))
        self.assertEqual(list(inv.expected(self.rom,13,0))[-1],("cell","FD02E8 0007 8ED9 01C0"))

    def test_menu_rows(self):
        self.assertEqual(sum(len(info[3]) for info in inv.SCREENS.values()),19)
        self.assertEqual(set(inv.SCREENS["replacement"][3]),set(inv.BAG)-{106,123})
        self.assertEqual(inv.SCREENS["inventory"][1]+8*16,448)
        self.assertEqual(inv.SCREENS["equipped"][1]+8*16,240)

    def test_wrong_quantity_or_missing_name_fails(self):
        image = Image.new("RGB",(512,448),"white")
        image.format = "PNG"
        for x,y in inv.ink(self.rom,self.rom[0x3D02E8:0x3D02F0]):
            image.putpixel((320+x,46+y),(8,8,8))
        with patch.object(inv.Image,"open",return_value=image),self.assertRaisesRegex(ValueError,"quantity"):
            inv.verify_screen("unused",self.rom,"inventory")
        blank = Image.new("RGB",(512,448),"white")
        blank.format = "PNG"
        with patch.object(inv.Image,"open",return_value=blank),self.assertRaisesRegex(ValueError,"lettering"):
            inv.verify_screen("unused",self.rom,"inventory")
