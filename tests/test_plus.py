"""Cross-feature integration, equipment pixels, opening storage and export guards."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from tools import batch, core_boot, inventory_english as inv, latin, latest, multibank
from tools import plus, plus_check as replay, popup_english as popup, regression as r, relocation


class PreviewPlus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = plus.build()
        cls.rom,cls.image,cls.audit = cls.build[:3]
        cls.labels = inv.candidates(cls.rom)

    def test_combined_image_round_trip(self):
        self.assertEqual(self.audit["dialogue"],"52fc92eada87e7d6327b180bc4206a150440cc83ad3bf85422b6cbb9a506d707")
        self.assertEqual(r.sha(self.image),"cc4235c472f25e72886d79f1e7297ac6fe99df16aa41c59485cf18313a39ba63")
        self.assertEqual(self.audit["stock_ranges"],3072)
        self.assertEqual(self.audit["changed_bytes"],59172)
        self.assertEqual(self.audit["checksum"],"F40F")
        patch_bytes = latest.ips(self.image,self.audit["spans"])
        self.assertEqual(r.sha(patch_bytes),"110fae1815e54171d6b262468a4df7ac097f5b0281e2faac3a9d843f41e457c5")
        self.assertEqual(latest.apply(self.rom,patch_bytes),self.image)

    def test_dialogue_preserved_outside_reviewed_edits(self):
        _,dialogue,audit,*_ = multibank.build()
        expected = bytearray(dialogue)
        expected[popup.START:popup.END] = popup.build(self.rom)[popup.START:popup.END]
        for pos,data in inv.edits(self.rom):
            expected[pos:pos+len(data)] = data
        header = relocation.HEADER
        expected[header:header+4] = self.image[header:header+4]
        self.assertEqual(bytes(expected),self.image)
        with self.assertRaisesRegex(ValueError,"Reserved inventory"):
            plus.plan(self.rom,dialogue,audit,[(multibank.TABLE,b"XYZ")])
        with self.assertRaisesRegex(ValueError,"Dialogue preview changed"):
            plus.plan(self.rom,self.image,audit,[])

    def test_inventory_watch_ranges(self):
        lua = (r.TEST/"compatibility.lua").read_text()
        self.assertIn("{0,0x400000,0x800000,0xC00000}",lua)
        for start,end in plus.ITEM_STORAGE:
            self.assertIn(f"watch(mirror+0x{start:06X},mirror+0x{end-1:06X})",lua)
        for pos,data in inv.edits(self.rom):
            if pos!=inv.CALL:
                self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in plus.ITEM_STORAGE))

    def test_hook_is_confined_to_the_item_caller(self):
        # The former DE4D hook delayed Snes9x even with no equipment menu open.
        self.assertEqual(self.image[0x5DE2D:0x5DE62],self.rom[0x5DE2D:0x5DE62])
        self.assertEqual(self.image[0x5D768:0x5D76B],bytes.fromhex("20 00 fa"))
        self.assertEqual(self.image[0x5D76B:0x5D77F],self.rom[0x5D76B:0x5D77F])

    def test_opening_rejects_inventory_reads_and_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for bank in (0,0x400000,0x800000,0xC00000):
                for start,end in plus.ITEM_STORAGE:
                    for pos,kind in ((start,"exec"),(end-1,"read")):
                        (folder/"storage.tsv").write_text(
                            f"257 {kind} {bank+pos:06X} 000000 0000 0 0\n")
                        with self.assertRaisesRegex(ValueError,"Unexpected "+kind):
                            replay.compat.storage(folder,self.build,[])

    def test_equipment_schedule_is_controller_only(self):
        button = core_boot.button
        self.assertTrue(all(button(t,"equipment")==button(t,"wait") for t in range(7800)))
        actual = [(t,button(t,"equipment")) for t in range(7800,8161) if button(t,"equipment")]
        expected = [(t+i,k) for t,k in [(7860,core_boot.SELECT),(7980,core_boot.A),(8070,core_boot.A)]
                    for i in range(4)]
        self.assertEqual(actual,expected)

    def test_missing_ink_and_neighbor_changes_fail(self):
        board = Image.new("RGB",(512,224),"white")
        translated = board.copy()
        for i,slot in enumerate(inv.inv.SCREENS["equipped"][3]):
            for x,y in latin.compose(self.labels[slot],batch.FONT)[0]:
                pixel = 111+x,47+16*i+y
                translated.putpixel(pixel,(8,8,8))
        self.assertEqual(replay.equipment_pixels(board,translated,"snes9x",self.labels),1303)
        for p in ((111,47),(240,126),pixel):
            broken = translated.copy()
            broken.putpixel(p,(200,200,200))
            with self.assertRaises(ValueError):
                replay.equipment_pixels(board,broken,"snes9x",self.labels)

    def test_export_needs_combined_replays(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(latest,"DEST",Path(tmp)/"latest-build"):
            for report in ({},{"passed":True,"images":{"multibank":self.audit["dialogue"]}},
                           {"passed":True,"images":{"multibank":self.audit["sha256"]},"ips":self.audit["ips"]}):
                with self.assertRaisesRegex(ValueError,"Missing combined preview"):
                    replay.export(self.build,report)
            self.assertFalse(list(Path(tmp).iterdir()))
