"""Regression checks on the full 52-entry trial and its replay checks."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import batch, cartridge, latest, multibank as mb, multibank_check as replay
from tools import regression as r, selector


class Multibank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.image,cls.report,cls.events,cls.rows,cls.markers = mb.build()

    def test_combined_image_and_font(self):
        self.assertEqual(r.sha(self.image),"52fc92eada87e7d6327b180bc4206a150440cc83ad3bf85422b6cbb9a506d707")
        self.assertEqual(self.report["pilot"],"8c19c71205e0f06b80fdfa044c84a2c91cf38f2db03f6c9392c748d7c43bba73")
        self.assertEqual(len(self.image),0x400000)
        self.assertEqual(self.report["used"],[7971,8026,7985])
        self.assertEqual(len(self.markers),1131)
        self.assertEqual(self.report["by_bank"],{"E1":426,"ED":365,"EF":340})
        self.assertEqual(latest.apply(self.rom,latest.ips(self.image,self.report["spans"])),self.image)
        self.assertTrue(self.image.startswith(batch.MASKS,cartridge.TRIAL_MASKS))
        self.assertTrue(self.image.startswith(batch.WIDTHS,cartridge.FINAL_WIDTHS))

    def test_moved_directory_and_corruption(self):
        self.assertEqual(self.report["directory"],dict(address="EDFC00",size=364,entries=52,
                                                        lookups=3072,unchanged=3020))
        self.assertEqual(self.image[selector.TABLE:selector.TABLE+28],b"\xff"*28)
        altered = bytearray(self.image)
        altered[mb.TABLE+4] ^= 1
        with self.assertRaisesRegex(ValueError,"directory"):
            selector.verify(self.rom,altered,self.rows,table=mb.TABLE)
        for n,a,b in self.rows:
            if n not in batch.PILOT:
                self.assertEqual(self.image[a:b],bytes.fromhex(self.events[f"{n:03X}"]["copy"]))

    def test_pool_guards(self):
        with self.assertRaisesRegex(ValueError,"does not fit"):
            mb.pack({"000":dict(copy="00"*(mb.SIZE+1))})
        with self.assertRaisesRegex(ValueError,"Invalid marker"):
            mb.bitmap([mb.BUS+mb.POOLS[0]])
        with patch.object(mb.storage,"reserved",return_value=[(mb.POOLS[1],mb.POOLS[1]+1)]):
            with self.assertRaisesRegex(ValueError,"Unavailable"):
                mb.validate_space(None,self.rom,self.report)

    def test_routes_cover_all_candidates(self):
        names = [name for name,_ in replay.routes(self.report)]
        self.assertEqual((len(names),len(set(names))),(49,49))
        self.assertEqual({name[-3:] for name in names[:-2]}|{"637"},
                         {k for k,e in self.events.items() if "copy" in e})
        self.assertTrue(replay.TRANSFERS.keys()<=set(names))
        self.assertEqual(sum(len(lines) for lines in replay.references().values()),45)

    def test_marker_return_must_consume_the_entire_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"windows.tsv"
            for end in (3,2):
                path.write_text(f"1 636 step ED6000 50\n1 636 glyph ED6001 80\n1 636 return ED600{end} 2C\n")
                args = Path(tmp),b"\x00"*0x2D6000+b"\x50\x80\x81\x2c",{0xED6001}
                if end==3:
                    self.assertEqual(replay.observe(*args)[1],args[2])
                else:
                    with self.assertRaisesRegex(ValueError,"Wrong English glyph return"):
                        replay.observe(*args)
