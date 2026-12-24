"""Independent checks on the private Pine target panel."""
import unittest
from unittest.mock import patch
from tools import item_target as t


class TargetLayout(unittest.TestCase):
    def test_stubs(self):
        resident=t.name_entry.assemble("item_target")
        self.assertEqual(resident[:4],bytes.fromhex("64068006"))
        self.assertEqual(resident[8:10],bytes.fromhex("85a4"))
        self.assertEqual(resident[48:51],bytes.fromhex("08c230"))
        self.assertEqual(resident.count(bytes.fromhex("547e5d")),2)
        self.assertEqual(0x5df950+len(resident),0x5df9b9)

    def test_decode_native_tiles(self):
        self.assertEqual(t.native_number(bytes.fromhex("002806280228"),0,3),10)
        for bad in ("02280028","05280228","2e200228","00200020"):
            with self.assertRaises(ValueError):
                t.native_number(bytes.fromhex(bad),0,2)


@unittest.skipUnless((t.pine.ROOT/"test.sfc").exists(),"Needs the local Pine cartridge")
class TargetPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=(t.pine.ROOT/"test.sfc").read_bytes()

    def test_source(self):
        titles=t.sources(self.image)
        self.assertEqual(len(titles),28)
        self.assertEqual(titles[4],"Loanne Noble")
        self.assertEqual(len(t.SYSTEM),17)
        self.assertEqual(t.SYSTEM[7],(157,428,"WP","SP:","WP"))

    def test_layout(self):
        raw=t.layout(self.image)
        self.assertEqual(len(raw),223)
        self.assertEqual(raw[:7],bytes.fromhex("91480454225622"))
        self.assertEqual(raw[-9:],bytes.fromhex("5e480100200020ff00"))
        self.assertEqual(len(t.digits.labels()),27*64)

    def test_edits(self):
        chunks=t.edits(self.image)
        self.assertEqual([(p,len(data)) for p,data in chunks],
                         [(0x5768f,5),(0x5777c,3),(0x57842,5),(0x5788e,3),
                          (0x5db000,1951),(0x5df460,1260),(0x5df950,105)])
        self.assertEqual(t.r.sha(t.apply(self.image)),t.TRIAL)
        with self.assertRaises(ValueError):
            t.edits(t.apply(self.image))

    def test_wrong_parent(self):
        for pc in (0x57691,0x5777c,0x57844,0x5788e,0x5d2cf,0x23f52e,0x5db000,0x5df460,0x5dffef):
            data=bytearray(self.image)
            data[pc]^=1
            with self.subTest(pc=hex(pc)),patch.object(t.pine,"SHA",t.r.sha(data)),self.assertRaises(ValueError):
                t.edits(data)

    @unittest.skipUnless((t.ROOT/"group/trial/image.sha256").exists(),"Needs local Mesen recordings")
    def test_recordings(self):
        results=t.verify()
        self.assertEqual(sum(v["states"] for v in results.values()),10564)
        self.assertEqual(sum(v["panels"] for v in results.values()),36)
        self.assertEqual(results["group"]["consecutive_frames"],187)
        self.assertEqual(sum(v["updates"] for v in results.values()),80)
