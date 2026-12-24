"""Guard the menu caller and the narrower Longsword battle window."""
import unittest

from PIL import Image

from tools import item_fields as fields, regression as r


class ShopFields(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()

    def test_name_callers_and_four_staging_slots(self):
        rows = [(0,"sram","8192"),(7877,"menu","00 00")]
        for caller,items in (("B182",fields.BUY),("64FC",fields.SELL),("B02F",[86])):
            rows.extend((7900,"item",f"{caller} {slot:02X} {512*(i%4):04X}") for i,slot in enumerate(items))
        rows.extend((frame,"screen",name) for frame,name in fields.SHOTS)
        rows.append((9010,"done","9010"))
        fields.verify_calls(rows,self.rom)
        rows[2] = (7900,"item","B182 09 0200")
        with self.assertRaisesRegex(ValueError,"tile offset"):
            fields.verify_calls(rows,self.rom)

    def test_command_width_depends_on_screen(self):
        widths = [(name,right-30,fields.latin.compose(text,fields.batch.FONT)[1])
                  for name,_,right,text in fields.BATTLE]
        self.assertEqual(widths,[("khamsin",82,44),("longsword",50,57),("hand_axe",82,51)])
        with self.assertRaisesRegex(ValueError,"border"):
            fields.battle_row(Image.new("RGB",(256,224)),self.rom,8,80)
