"""Byte-level checks for the Roster cartridge and the file-selection suite."""
import struct
import unittest

from PIL import Image
from tools import latest, party_names, regression as r, roster, save_labels, savegame, slot_check


class Roster(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = roster.player_names.build()
        cls.trial = roster.build(cls.parent)

    def test_combined_cartridge(self):
        rom,image,report,*_ = self.trial
        self.assertEqual(r.sha(image),"59f9c206c08ccb4fe1d8569adefe4e1d5a936692c721f62d62c7403bb04b4b30")
        patch = latest.ips(image,report["spans"])
        self.assertEqual(r.sha(patch),"a91bbbb0a82c81a16a4c044e97a9b26fd6c85c2d53628c30b2c5c4089a8ec35b")
        self.assertEqual(latest.apply(rom,patch),image)
        self.assertEqual((len(image),report["passages"],len(self.trial[5])),(4194304,101,1198))

    def test_control_restores_just_party_hooks_and_checksum(self):
        image = self.trial[1]
        control,_ = roster.controls(self.parent,self.trial)
        data = bytearray(image)
        for pos in party_names.HOOKS:
            data[pos:pos+3] = self.parent[1][pos:pos+3]
        data[0xFFDC:0xFFE0] = control[0xFFDC:0xFFE0]
        self.assertEqual(control,bytes(data))

    def test_overlap_and_occupied_storage(self):
        with self.assertRaisesRegex(ValueError,"Unsafe replacement"):
            roster.combine(self.parent,[(0x5CE33,b"\x20\x90")])
        for pos in (save_labels.DATA,0x5FA90,0x5FF70,0x5CE33,0x5D813,0x3D1FFA,0x580D1):
            data = bytearray(self.parent[1])
            data[pos] ^= 1
            with self.subTest(pos=pos),self.assertRaisesRegex(ValueError,"Occupied|Changed"):
                save_labels.edits(data)

    def test_deduplicated_tile_records(self):
        data = save_labels.tiles()
        self.assertEqual(len(data),1216)
        offsets = [p-0xB900 for p in struct.unpack("<64H",data[:128])]
        self.assertEqual(set(offsets),set(range(128,len(data),32)))
        self.assertEqual(offsets[:8],offsets[14:22])
        self.assertNotEqual(offsets[8:11],offsets[22:25])

    def test_save_matrix(self):
        cases = list(slot_check.matrix())
        self.assertEqual(len({x[0] for x in cases}),36)
        writes = {label for label,_,_,source in cases if not source}
        self.assertEqual(len(writes),9)
        self.assertEqual(writes,{source for _,_,_,source in cases if source})

    def test_overwrite_cancellation(self):
        final = bytearray(savegame.BLANK)
        final[1] = 2
        for i,offset in enumerate((2,2732,5462)):
            final[offset] = i
            final[offset+248:offset+256] = bytes.fromhex("8791a99650505050")
        final = bytes(final)
        times = (9740,9850,10060,10150,10285,10385,10500,10790,10890,11165,11260,11490)
        stages = [r.sha(savegame.BLANK)]+["first"]*5+["overwrite"]*2+["two"]*2+[r.sha(final)]*2
        samples = dict(zip(map(str,times),stages))
        slot_check.verify_transitions(samples,final)
        samples["10285"] = "overwrite"
        with self.assertRaisesRegex(ValueError,"timing"):
            slot_check.verify_transitions(samples,final)

    def test_highlight_colour(self):
        image = Image.new("RGB",(32,16),"white")
        points,width = slot_check.latin.compose("Yes",slot_check.batch.FONT)
        for x,y in points:
            image.putpixel((x+(32-width)//2-1,y),(0,0,255))
        slot_check.label_pixels(image,0,0,("Yes",2,True),True)
        with self.assertRaisesRegex(ValueError,"Changed label"):
            slot_check.label_pixels(image,0,0,("Yes",2,True))
