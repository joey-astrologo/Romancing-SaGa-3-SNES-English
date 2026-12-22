"""The relocated font and event directory must coexist on one cartridge."""
from contextlib import closing
import sqlite3
import unittest
from unittest.mock import patch

from tools import cartridge, combined, font_slots, regression as r, savegame, selector, selector_probe


class IntegratedCartridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom, layout, room = r.verify_db(r.rom_bytes())
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.args = rom, layout, r.opening_fit.measure(db,rom,layout), room, r.font.english(db)
        cls.image, cls.records, cls.pages, cls.info = combined.build(*cls.args,**combined.VARIANTS["integrated"])

    def test_image_and_layout(self):
        self.assertEqual(r.sha(self.image),"d02bb190b9e4ac54cf5ee6cdd59432a3bc9cfb39aa7b05e43ca3a148270c6aa7")
        self.assertEqual(self.info["checksum"],"CC61")
        self.assertEqual(self.info["changed_bytes"],3990)
        self.assertEqual(self.info["directory"]["unchanged"],3070)
        self.assertEqual(self.info["font_storage"],dict(slots=128,masks="EDD000",widths="FA5A80"))
        self.assertEqual(self.info["glyphs"],36)
        self.assertEqual(self.image[0x3A5AA4:0x3A5B01],b"\xff"*93)
        self.assertEqual(self.image[0x2DD900:0x2DF000],b"\xff"*(92*64))
        self.assertEqual(self.image[0x3CE3F1:0x3CED80],b"\xff"*2447)

    def test_independent_changes_compose_exactly(self):
        # Merge differences from the two independent trials, excluding the checksum.
        base, records, pages, info = combined.build(*self.args)
        self.assertEqual((self.records,self.pages,self.info["events"]),(records,pages,info["events"]))
        expected = bytearray(base)
        for option in ("storage","directory"):
            trial,_,_,trial_info = combined.build(*self.args,**{option: True})
            for span in info["spans"] + trial_info["spans"]:
                pos = int(span["offset"],16)
                if pos == 0xFFDC:
                    continue
                for i in range(pos,pos+span["size"]):
                    if trial[i] != base[i]:
                        self.assertIn(expected[i],(base[i],trial[i]))
                        expected[i] = trial[i]
        expected[0xFFDC:0xFFE0] = self.image[0xFFDC:0xFFE0]
        self.assertEqual(expected,self.image)

    def test_protect_unused_width_slots_and_renderer(self):
        for pos in (0x3A5AA5,0x3A5B00,0x3A5C80,0x3A5E00):
            with self.subTest(pos=pos), patch.object(selector,"TABLE",pos), self.assertRaisesRegex(ValueError,"overlaps"):
                combined.build(*self.args,storage=True,directory=True)

    def test_stress_table_cannot_consume_font_space(self):
        rows = [(i,0x110000+i,0x110001+i) for i in range(593)]
        for addr in (0x2DC400,0x2DD900,0x2DEFFF):
            with self.assertRaisesRegex(ValueError,"reserved font"):
                selector_probe.stress_image(self.args[0],self.image,rows,addr)
        trial = selector_probe.stress_image(self.args[0],self.image,rows,0x2D6000)
        self.assertEqual(trial[0x2DD000:0x2DF000],self.image[0x2DD000:0x2DF000])
        self.assertEqual(trial[0x2D6000:0x2D7037],selector.encode(rows))

    def test_real_renderer_collision(self):
        # The 385-byte renderer would reach one byte into the FA:5E20 table.
        with patch.object(cartridge,"TRIAL_CODE",0x3A5CA0), self.assertRaisesRegex(ValueError,"overlaps"):
            combined.build(*self.args,storage=True,directory=True)

    def test_all_spare_slots_have_ink_and_the_same_width(self):
        trial, mapped = font_slots.fixture(self.image,self.pages,36)
        self.assertEqual(sum(trial)&65535,int.from_bytes(trial[0xFFDE:0xFFE0],"little"))
        self.assertEqual(trial[0x3A5B00],255)
        self.assertEqual(trial[0x3A5800:0x3A5AA4],self.image[0x3A5800:0x3A5AA4])
        self.assertEqual(trial[0x3A5B01:0x3A6000],self.image[0x3A5B01:0x3A6000])
        self.assertEqual(trial[0x2DD000:0x2DD900],self.image[0x2DD000:0x2DD900])
        seen = []
        for page,fixture in zip(self.pages,mapped):
            self.assertEqual(page.lines,fixture.lines)
            for (p,before),(q,after) in zip(page.dispatches(),fixture.dispatches()):
                self.assertEqual((p,before[0],len(before)),(q,after[0],len(after)))
                self.assertEqual(trial[p:p+len(after)],after)
                for src,dst in zip(before,after):
                    if src == dst:
                        continue
                    seen.append(dst)
                    a = 0x2DD000+(src-128)*64
                    b = 0x2DD000+(dst-128)*64
                    self.assertTrue(any(trial[b:b+64]))
                    self.assertEqual(trial[b:b+64],self.image[a:a+64])
                    self.assertEqual(trial[0x3A5A80+dst-128],self.image[0x3A5A80+src-128])
        self.assertEqual(seen,list(range(164,256)))

    def test_slot_probe_requires_free_space_and_real_tokens(self):
        for pos,msg in ((0x3A5B00,"occupied"),(0x2DEFFF,"occupied"),
                        (self.pages[0].start,"Unexpected opening token")):
            trial = bytearray(self.image)
            trial[pos] ^= 1
            with self.assertRaisesRegex(ValueError,msg):
                font_slots.fixture(trial,self.pages,36)
        with self.assertRaisesRegex(ValueError,"Insufficient"):
            font_slots.fixture(self.image,self.pages[:1],36)

    def test_save_coverage(self):
        routes = set(savegame.combined_loads("integrated","combined"))
        self.assertEqual(len(routes),27)
        for reader in r.LIBRETRO:
            for writer in r.LIBRETRO:
                self.assertIn((reader,writer,"japanese","integrated"),routes)
                self.assertIn((reader,writer,"integrated","japanese"),routes)
            for src,dst in (("integrated","combined"),("combined","integrated"),("integrated","integrated")):
                self.assertIn((reader,reader,src,dst),routes)
