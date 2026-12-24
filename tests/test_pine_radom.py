"""Verify the post-victory transfer on top of the independent Pine build."""
import unittest
from tools import pine_radom as joined


class PostVictory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=joined.pine.build(joined.pine.forest.control())
        cls.image=joined.build(cls.base)
        cls.report=joined.verify(joined.ROOT,cls.image)

    def test_unchanged_army_entry(self):
        self.assertEqual(self.image[0x3c30ca:0x3c3106],self.base[0x3c30ca:0x3c3106])
        self.assertEqual(self.image[0x3c3106:0x3c3108],bytes.fromhex("4f5c"))
        self.assertEqual(self.report["markers"],1270)
        self.assertEqual(self.report["slots"],3072)
        with self.assertRaises(ValueError):
            joined.build(self.image)

    def test_battle_and_live_name(self):
        data=self.report["field"]
        self.assertEqual(data["battle_frames"],7099)
        self.assertEqual(data["godwin"],37262)
        self.assertEqual(data["idle"],38448)
        self.assertEqual(data["pixels"],[2958,5308,5799,5888])

    def test_party_replays(self):
        self.assertEqual(sum(row["frames"] for row in self.report["forest"]),54517)
