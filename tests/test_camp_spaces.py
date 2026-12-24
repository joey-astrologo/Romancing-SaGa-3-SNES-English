"""The new gaps must preserve every name, frame and input on the real camp routes."""
import unittest
from tools import camp_spaces as s, camp_widths


class Spacing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=(s.party.ROOT/"test.sfc").read_bytes()
        cls.image=s.build(cls.base)
        cls.root=s.ROOT/"final"

    def test_calls_and_controls(self):
        report=s.verify(self.root,self.image)
        self.assertEqual((report["frames"],report["screens"]),(214590,238))
        self.assertEqual([d["lookups"] for d in report["routes"].values()],[23]*6)

    def test_all_residues(self):
        report=camp_widths.verify(self.root/"widths",self.image,candidate=s.SHA,controls=self.root)
        self.assertEqual(len(report["cases"]),16)
        self.assertEqual(report["natural_frames"],8)

    def test_preserve_script_and_dispatch(self):
        self.assertEqual(s.r.sha(self.image),s.SHA)
        self.assertEqual(self.base[0x420000:0x428000],self.image[0x420000:0x428000])
        self.assertEqual(self.base[0x6a200:0x6a400],self.image[0x6a200:0x6a400])
        for pc in s.COPIES:
            self.assertEqual(self.image[pc],self.image[pc+0x8000])
        self.assertEqual(self.image[0x415812:0x415814],bytes.fromhex("305c"))
        with self.assertRaises(ValueError):
            s.build(self.image)

    def test_reject_dropped_marker(self):
        with self.assertRaises(ValueError):
            s.original_cursors([])
