"""Private build export and experimental font placement."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from tools import cartridge, combined, latest, lettering, name_window, regression as r, savegame


class Latest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom, layout, room = r.verify_db(r.rom_bytes())
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.args = rom, layout, r.opening_fit.measure(db,rom,layout), room, r.font.english(db)
        cls.image,_,_,cls.report = combined.build(*cls.args)

    def test_two_scene_bold_matches_review_and_patch(self):
        options = combined.VARIANTS["bold"]
        self.assertIs(options["face"], lettering.BOLD)
        image, records, pages, report = combined.build(*self.args, **options)
        self.assertEqual(r.sha(image), "e1737cf22a5f2d44d3f2c689c6720b95606941dc25ef4a6023e28ccd4de0a7c5")
        self.assertEqual(report["events"], self.report["events"])
        self.assertEqual(image[cartridge.LETTERS:cartridge.FINAL_WIDTHS],
                         name_window.default_masks("Sarah", lettering.BOLD))
        reviewed = combined.build(*self.args, **combined.VARIANTS["integrated"], face=lettering.BOLD)
        self.assertEqual(r.sha(reviewed[0]), "adf705af8c62a6a034b43d9fb75abc7fa77a6f76b291b172ff3ab42e7ea80e5d")
        self.assertEqual((records, pages), reviewed[1:3])
        self.assertEqual(image[0x3CE400:0x3CED00], reviewed[0][0x2DD000:0x2DD900])
        data = latest.ips(image, report["spans"])
        self.assertEqual(r.sha(data), "a5da15a7c45c882f1a0c1aabe576fdec1ef497cd7d30ad28111b6b39cfc1bf6d")
        self.assertEqual(latest.apply(self.args[0], data), image)

    def test_bold_cannot_clip_or_drop_letters(self):
        missing = lettering.BOLD.copy()
        del missing["S"]
        with self.assertRaisesRegex(ValueError, "Incomplete alphabet"):
            combined.build(*self.args, face=missing)
        with self.assertRaisesRegex(ValueError, "overflow"):
            combined.build(*self.args, face=dict(lettering.BOLD, l=(1, "ff"*10)))

    def test_patch_and_save_survive_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            save = dest/Path(latest.ROM).with_suffix(".srm")
            save.write_bytes(b"existing save")
            for _ in range(2):
                latest.export(self.args[0],self.image,self.report,dest)
            self.assertEqual(save.read_bytes(),b"existing save")
            self.assertEqual((dest/latest.ROM).read_bytes(),self.image)
            data = (dest/latest.PATCH).read_bytes()
            self.assertEqual(len(data),4047)
            self.assertEqual(latest.apply(self.args[0],data),self.image)
            self.assertEqual(data[:10],bytes.fromhex("50 41 54 43 48 00 1B 86 00 04"))
            self.assertEqual(data[-3:],b"EOF")

    def test_export_fails_before_replacing_good_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest/latest.ROM).write_bytes(b"original")
            with self.assertRaisesRegex(ValueError,"Japanese"):
                latest.export(self.image,self.image,self.report,dest)
            with self.assertRaisesRegex(ValueError,"reproduce"):
                latest.export(self.args[0],self.image,dict(self.report,spans=self.report["spans"][:-1]),dest)
            self.assertEqual((dest/latest.ROM).read_bytes(),b"original")

    def test_literal_ips_bounds(self):
        for pos,size in (("0",0),("454F46",1),("5",1),("0",65536)):
            with self.assertRaises(ValueError):
                latest.ips(b"12345",[dict(offset=pos,size=size)])
        for data in (b"PATCH",b"PATCHEOFEOF",b"PATCH\0\0\0\0\x02AEOF",b"PATCH\0\0\0\0\0EOF"):
            with self.assertRaises(ValueError):
                latest.apply(b"12345",data)

    def test_trial_has_same_scripts_and_masks(self):
        trial,_,_,report = combined.build(*self.args,storage=True)
        self.assertEqual(r.sha(trial),"c744cbf24176b8630f3e72f6e3085be7123cf32cc07bf8cfd71d31349c88601a")
        self.assertEqual(report["events"],self.report["events"])
        self.assertEqual(report["stock_ranges"],3072)
        self.assertEqual(trial[0x2DD000:0x2DD900],self.image[0x3CE400:0x3CED00])
        self.assertEqual(trial[0x3CE3F1:0x3CED80],b"\xff"*0x98F)
        self.assertEqual(trial[0x3A5AC0:0x3A5C80],b"\xff"*0x1C0)
        for a,b in ((0x3CE060,0x3CE3F1),(0x3A5800,0x3A58D7),(0x3A5A00,0x3A5AA4)):
            self.assertEqual(self.image[a:b],trial[a:b])

    def test_trial_requires_full_allocation(self):
        for addr in (0x2DC3BF,0x2DE001):
            with patch.object(cartridge,"TRIAL_MASKS",addr), self.assertRaisesRegex(ValueError,"placement"):
                combined.build(*self.args,storage=True)

    def test_mask_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest/"english.tsv").write_text("585C 50 0000 2942 FA5A81 FA5A82 FA5A80 FA5A81\n")
            (dest/"masks.bin").write_bytes(b"\x01\x00")
            self.assertEqual(combined.verify_masks(dest,False),2)
            (dest/"masks.bin").write_bytes(b"\x00\x01")
            with self.assertRaisesRegex(ValueError,"mask sequence"):
                combined.verify_masks(dest,False)

    def test_storage_saves(self):
        extra = set(savegame.combined_loads("storage","combined"))
        self.assertEqual(len(extra),27)
        self.assertFalse(extra.intersection(savegame.combined_loads()))
        for core in r.LIBRETRO:
            self.assertIn((core,core,"combined","storage"),extra)
            self.assertIn((core,core,"storage","combined"),extra)
