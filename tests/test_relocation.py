"""Check the exact edits, original layout and evidence for the cross-bank trial."""
import struct
import unittest
from unittest.mock import patch

from tools import regression as reg, relocation as move, room, sfc


class TrialImage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        cls.image, cls.report = move.build(cls.rom)

    def test_bank_tails_and_empty_slots(self):
        banks = move.banks(self.rom)
        self.assertEqual([(key,b["end"],b["ff_bytes"],b["empty"]) for key,b in banks.items()],
                         [("3A",0x3A57D7,2089,50), ("3B",0x3BFFF9,7,159), ("3C",0x3CE029,3415,138)])
        for b in banks.values():
            start, end = b["end"], b["end"]+b["ff_bytes"]
            self.assertEqual(self.rom[start:end], b"\xff"*b["ff_bytes"])
            if end & 65535:
                self.assertNotEqual(self.rom[end], 255)

    def test_exact_diff_and_checksum(self):
        self.assertEqual(reg.sha(self.rom), sfc.SHA256)
        self.assertEqual(len(self.image), 4194304)
        self.assertEqual(reg.sha(self.image), "3ef26b7510c97fb03fb28e6447f582f105c6d17ff66535ee73a04ba6962dfe35")
        self.assertEqual(self.report["changed_bytes"], 112)
        self.assertEqual(self.image[0x1B86:0x1B8A], bytes.fromhex("22 00 58 FA"))
        self.assertEqual(self.image[0x3A5840:0x3A5886], self.rom[room.START:room.END])
        inv, total = struct.unpack_from("<HH", self.image, 0xFFDC)
        self.assertEqual(total ^ inv, 65535)
        self.assertEqual(sum(self.image) & 65535, total)
        restored = bytearray(self.image)
        for pos, size in ((0x1B86,4), (0xFFDC,4), (0x3A5800,34), (0x3A5840,70)):
            restored[pos:pos+size] = self.rom[pos:pos+size]
        self.assertEqual(restored, self.rom)

    def test_all_original_ranges_and_payloads_survive(self):
        old = list(sfc.event_ranges(self.rom))
        self.assertEqual(len(old), 3072)
        self.assertEqual(old, list(sfc.event_ranges(self.image)))
        self.assertEqual([(a,b) for _,_,a,b in old[0x400:0x403]],
                         [(0x3B0800,0x3B08B4), (0x3B08B4,0x3B08FA), (0x3B08FA,0x3B090A)])
        for _,_,a,b in old:
            self.assertEqual(self.rom[a:b], self.image[a:b])

    def test_reject_unexpected_edits_and_repeat_application(self):
        with self.assertRaisesRegex(ValueError, "pristine"):
            move.build(self.image)
        with self.assertRaisesRegex(ValueError, "length"):
            move.audit(self.rom, self.image[:-1])
        for address in (0x1B86,0xFFDD,0x3A580B,0x3A5822,0x3A5845,0x3A5886,
                        0x3B0000,0x3B0002,room.START-1,room.START,room.END,0x3FFFFF):
            bad = bytearray(self.image)
            bad[address] ^= 1
            with self.subTest(address=address), self.assertRaises(ValueError):
                move.audit(self.rom, bad)

    def test_unsafe_placement_rejected(self):
        for start in (0x3A5801, 0x3A5FF0, 0x3AFFF0, 0x3BFFF9):
            with patch.object(move, "START",start), patch.object(move, "END",start+70):
                with self.assertRaises(ValueError):
                    move.build(self.rom)


class TrialTrace(unittest.TestCase):
    reference = [(0,"event","401 FB 08B4 08FA"), (0,"fetch","FB08B4"),
                 (10,"gate","08B6 1 A"), (10,"transfer","FB08B9 842"),
                 (10,"event","842 FC 0EA1 1149")]
    moved = [(0,"selector","401"), (0,"event","401 FA 5840 5886"), (0,"fetch","FA5840"),
             (10,"gate","5842 1 A"), (10,"transfer","FA5845 842"),
             (10,"selector","842"), (10,"event","842 FC 0EA1 1149")]

    def test_only_room_addresses_may_change(self):
        move.compare_traces(self.reference, self.moved)
        for step, value in ((0,"400"), (1,"401 FB 08B4 08FA"), (1,"401 FA 5840 5885"),
                            (2,"FB08B4"), (2,"FA5886"), (2,"FA5841"), (3,"5842 2 A"),
                            (4,"FA5845 843"), (6,"842 FA 0EA1 1149")):
            bad = self.moved.copy()
            bad[step] = (*bad[step][:2],value)
            with self.subTest(step=step), self.assertRaises(ValueError):
                move.compare_traces(self.reference, bad)

    def test_selector_and_frame_order(self):
        early = self.moved.copy()
        early[3] = (9,*early[3][1:])
        for bad in (early,self.moved[1:],self.moved[:-1],self.moved[:1]+self.moved,
                    self.moved[:3]+self.moved[4:]):
            with self.assertRaises(ValueError):
                move.compare_traces(self.reference, bad)
