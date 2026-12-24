"""Checks for the combined BLIND and reviewed inventory preview."""
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from tools import batch, inventory_english as inv, item_review, latin, latest, plus, plus_check
from tools import popup_english, popup_status, regression as r, relocation


class ExpandedPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = plus.build(expanded=True)
        cls.rom,cls.image,cls.audit = cls.build[:3]
        cls.labels = inv.reviewed_names(cls.rom)

    def test_rom_and_patch(self):
        self.assertEqual(r.sha(self.image),"a0c31d71c1020593b6f5bda9ac366213795607c98b9e3c7ef77567a5a9ef4edc")
        self.assertEqual(len(self.image),4194304)
        self.assertEqual(self.audit["stock_ranges"],3072)
        self.assertEqual(self.audit["checksum"],"69C2")
        self.assertEqual(self.audit["changed_bytes"],60081)
        ips = latest.ips(self.image,self.audit["spans"])
        self.assertEqual(r.sha(ips),"3c931d51e1ef3e3fe132cc49b6b8f5200f01c2dc3f72f12b683b47a0e0405183")
        self.assertEqual(latest.apply(self.rom,ips),self.image)

    def test_plus_change_boundaries(self):
        _,older,*_ = plus.build()
        expected = bytearray(older)
        blind = popup_status.build(self.rom)
        for pos,size,_ in popup_status.RECORDS:
            self.assertNotEqual(older[pos:pos+size],blind[pos:pos+size])
            expected[pos:pos+size] = blind[pos:pos+size]
        for pos,data in inv.edits(self.rom,reviewed=True):
            expected[pos:pos+len(data)] = data
        start = relocation.HEADER
        expected[start:start+4] = self.image[start:start+4]
        self.assertEqual(bytes(expected),self.image)
        self.assertEqual(self.image[0x3D0280:0x3D0A80],self.rom[0x3D0280:0x3D0A80])

    def test_all_label_pixels_and_strip_bounds(self):
        # Read the table as the SNES does, independently of the Python packer.
        ids = self.image[inv.TABLE:inv.TABLE+256]
        self.assertEqual(ids[255],0)
        self.assertEqual(set(ids[:255]),set(range(1,245)))
        self.assertEqual(self.labels[167],"Mystery Suit")
        self.assertEqual(len(item_review.PLACEHOLDERS),9)
        used = set()
        for slot in range(255):
            wanted = {(x-1,y) for x,y in latin.compose(self.labels[slot],batch.FONT)[0]}
            actual = set()
            for col,word in enumerate(struct.unpack_from("<16H",self.image,inv.INDEX+32*(ids[slot]-1))):
                pos = 0x40000+2*word
                used.add(pos)
                for y,byte in enumerate(self.image[pos:pos+16]):
                    actual.update((8*col+x,y) for x in range(8) if byte & (128>>x))
            self.assertEqual(wanted,actual,slot)
        self.assertEqual(used,set(range(0x4CF60,0x50000,16))|set(range(0x5FC00,0x5FF70,16)))
        self.assertEqual(self.audit["inventory"],dict(slots=255,distinct=244,strips=833,
                                                      raw_bytes=65280,indexed_bytes=21392))

    def test_atlas_never_wraps(self):
        self.assertEqual(inv.atlas_layout(802*16),(0x4D000,12288))
        for size in (803*16,842*16):
            self.assertEqual(inv.atlas_layout(size),(0x4CF60,12448))
        for size in (0,17,843*16):
            with self.assertRaisesRegex(ValueError,"atlas overflow"):
                inv.atlas_layout(size)

    def test_missing_or_colliding_reviews(self):
        additions = item_review.additions(self.rom)
        for corrupt in ({**additions,255:"Khamsin"},{**additions,0:"Balm"},
                        {k:v for k,v in additions.items() if k!=167}):
            with patch.object(item_review,"additions",return_value=corrupt):
                with self.assertRaisesRegex(ValueError,"14 unresolved"):
                    inv.reviewed_names(self.rom)
        with self.assertRaisesRegex(ValueError,"slot or spelling"):
            inv.edits(self.rom,{194:"Three Juice"},reviewed=True)

    def test_only_adjacent_blind_tiles_may_change(self):
        original = bytes(5152)
        combined = bytearray(original)
        for index,tile in popup_status.changed_tiles().items():
            if index<128:
                begin = 1056+32*index
                combined[begin:begin+32] = tile
        for frame in (11048,11082,12726,12760):
            popup_english.compare(combined,original,frame,blind=True)
            with self.assertRaises(ValueError):
                popup_english.compare(combined,original,frame)
        for frame in (11047,11083,12725,12761):
            with self.assertRaises(ValueError):
                popup_english.compare(combined,original,frame,blind=True)
        for offset in (0,962,1056,1056+32*0x6D,1056+32*0x6F,5151):
            corrupt = combined.copy()
            corrupt[offset] ^= 1
            with self.assertRaises(ValueError):
                popup_english.compare(corrupt,original,11072,blind=True)

    def test_missing_blind_evidence_blocks_export(self):
        report = dict(passed=True,images={"multibank":r.sha(self.image)},ips=self.audit["ips"],
                      inventory={"english":255},windows=14,dialogue={"lines":98},
                      effects={"miss":31,"stun":31},saves=dict(writes=9,reloads=27,screens=171),
                      equipment=plus_check.core_room.CORES,mesen=plus_check.compat.ROUTES,
                      cores=[f"{core}-{key}" for core,key in plus_check.compat.core_cases()])
        with tempfile.TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)/"latest-build"):
            with self.assertRaisesRegex(ValueError,"Missing combined"):
                plus_check.export(self.build,report)
            self.assertFalse(list(Path(tmp).iterdir()))
