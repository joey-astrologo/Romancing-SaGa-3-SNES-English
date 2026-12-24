"""The target panel must keep the compact left column and all item use updates."""
from pathlib import Path
import tempfile
import unittest

from tools import item_target_join as joined

target=joined.target


class JoinedMasks(unittest.TestCase):
    def test_mask(self):
        data=bytearray(64)
        data[2]=0x80
        data[62]=1
        self.assertEqual(joined.mask(data),{(0,0),(0,1),(31,12),(31,13)})
        data[1]=1
        with self.assertRaises(ValueError):
            joined.mask(data)
        with self.assertRaises(ValueError):
            joined.mask(bytes(63))


@unittest.skipUnless(joined.CART.exists(),"Needs local Ash image")
class JoinedControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=joined.CART.read_bytes()

    def test_same_control(self):
        restored=joined.control(self.image)
        self.assertEqual(joined.r.sha(restored),joined.BASE)
        self.assertTrue(all(self.image[a:b]==restored[a:b] for a,b in joined.PARTY))
        out=bytearray(restored)
        for pos,buf in target.edits(joined.party_digits.ROM.read_bytes()):
            out[pos:pos+len(buf)]=buf
        self.assertEqual(target.pine.join.banner.checksum(out),self.image)

    def test_damaged_join(self):
        for pc in (0x5d06b,0x5e7000,0x57842,0x5df980):
            bad=bytearray(self.image)
            bad[pc]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                joined.control(bad,candidate=joined.r.sha(bad))


@unittest.skipUnless(all((d/"image.sha256").exists() for mode in target.CASES
                         for d in target.folders(joined.ROOT,mode)),"Needs joined captures")
class JoinedCaptures(unittest.TestCase):
    def test_four_pairs(self):
        result=joined.verify(joined.ROOT,joined.CART.read_bytes())
        self.assertEqual(result["base"],joined.BASE)
        rows=result["cases"]
        self.assertEqual(set(rows),set(target.CASES))
        self.assertEqual(sum(r["party_rows"] for r in rows.values()),36)
        self.assertEqual(rows["group"]["consecutive_frames"],187)
        self.assertEqual(sum(r["states"] for r in rows.values()),10564)
        self.assertEqual(sum(r["actors"] for r in rows.values()),316)

    def test_frame_pin(self):
        folder=target.folders(joined.ROOT,"switch")[0]
        trace=(folder/"trace.tsv").read_bytes()
        self.assertIn(b"7891\tstate\t",trace)
        with tempfile.TemporaryDirectory() as scratch:
            temp=Path(scratch)
            (temp/"trace.tsv").write_bytes(trace.replace(b"7891\tstate\t",b"7890\tstate\t"))
            with self.assertRaisesRegex(ValueError,"timestamp"):
                joined.joined_history("switch",temp)

    def test_reject_changed_digits(self):
        folder=target.folders(joined.ROOT,"restore")[1]
        vram=bytearray((folder/"9600.vram").read_bytes())
        vram[0xfe*16+2]^=1
        with tempfile.TemporaryDirectory() as scratch:
            temp=Path(scratch)
            (temp/"9600.vram").write_bytes(vram)
            for suffix in ("bin","png"):
                path=folder/("9600."+suffix)
                (temp/path.name).write_bytes(path.read_bytes())
            with self.assertRaisesRegex(ValueError,"upload"):
                joined.party_screen(temp,joined.CART.read_bytes(),9600,1)
