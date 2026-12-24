"""Keep the expanded trial and its evidence tied to the same cartridge."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import ash as a, ash_review


class Ash(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=a.ROOT/"base"
        cls.base=(a.party.ROOT/"test.sfc").read_bytes()
        cls.image,extra=a.layers(cls.base)
        cls.report=a.check_routes(cls.root,cls.image,extra)

    def test_combination(self):
        self.assertEqual(a.r.sha(self.image),a.SHA)
        self.assertEqual(len(self.image),0x800000)
        self.assertEqual(self.base[0xffe0:0x50000],self.image[0xffe0:0x50000])
        self.assertEqual(self.base[0x420000:0x428000],self.image[0x420000:0x428000])
        with self.assertRaisesRegex(ValueError,"Wrong party"):
            a.layers(self.image)
        with self.assertRaisesRegex(ValueError,"Unknown spell"):
            a.layers(self.base,spells="untested")

    def test_overlapping_claim(self):
        with patch.object(a.item_target,"edits",return_value=[(0x550000,b"X")]):
            with self.assertRaisesRegex(ValueError,"Collision"):
                a.layers(self.base)

    def test_army(self):
        battle=self.report["army"]
        self.assertEqual((battle["battle_frames"],battle["idle"]),(18347,50997))
        self.assertEqual([x[1] for x in battle["translated"]],[50554,50909])

    def test_names(self):
        self.assertEqual(self.report["camp"]["frames"],214590)
        self.assertEqual(self.report["camp"]["screens"],238)
        cases=self.report["widths"]["cases"]
        self.assertEqual({d['residue'] for d in cases.values()},set(range(16)))
        self.assertEqual([row["gap"] for d in cases.values() for row in d["rows"].values()],[5]*64)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/"camp").symlink_to(self.root/"camp",target_is_directory=True)
            ash_review.lettering(root)
            self.assertIn("35 px wide",(root/"lettering.html").read_text())

    def test_return_to_field(self):
        forest=self.report["forest"]
        self.assertEqual((forest["frames"],forest["screen_pairs"]),(54517,104))
        self.assertEqual([row["return_delta"] for row in forest["items"]],[0]*8)
        self.assertEqual([row["name"] for row in forest["items"] if row["roaming"]],
                         ["Balm","Panacea","Everfrost Crystal"])

    def test_protect_existing_files(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(a.r,"WORK",Path(folder)):
            with self.assertRaises(ValueError):
                a.stage(self.base)
            target=a.stage(self.image)
            self.assertEqual(a.stage(self.image),target)
            self.assertEqual(target.read_bytes(),self.image)
            target.write_bytes(b"another build")
            with self.assertRaises(ValueError):
                a.stage(self.image)
            self.assertEqual(target.read_bytes(),b"another build")
