"""Cross-check the complete spell corpus after adding two party positions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless

from tools import magnolia_slots_matrix as m


class PositionMatrix(TestCase):
    def test_unique_paths(self):
        routes=list(m.paths())
        self.assertEqual(len({q[2]for q in routes}),116)
        self.assertEqual({q[1]for q in routes},set(range(0xaa,0xd4)))
        self.assertEqual(routes[0],("ordinary",0xbf,""))

    def test_different_action_frame(self):
        with TemporaryDirectory()as folder:
            dirs=[Path(folder)/k for k in ("before","after")]
            for i,d in enumerate(dirs):
                d.mkdir()
                (d/"clocks.tsv").write_text(f"{10572+i} C23817 100 174\n")
            with self.assertRaisesRegex(ValueError,"action frame"):
                m.timing(*dirs)

    def test_brightness_requires_same_vblank_scanline(self):
        with TemporaryDirectory()as folder:
            dirs=[Path(folder)/k for k in ("before","after")]
            for i,d in enumerate(dirs):
                d.mkdir()
                (d/"light.tsv").write_text(f"10631 002100 80 229 {300+i*4} 1\n")
            self.assertEqual(m.timing(*dirs),{"light.tsv":[[0,4]]})
            for change in ("80 230","0F 229","80 224"):
                (dirs[1]/"light.tsv").write_text(f"10631 002100 {change} 304 1\n")
                with self.assertRaisesRegex(ValueError,"brightness"):
                    m.timing(*dirs)

    @skipUnless((m.ROOT/"results.json").exists(),"requires local 116-pair corpus")
    def test_verified_pairs(self):
        result=m.verify()
        self.assertEqual(result["summary"],dict(comparisons=116,casts=57,distinct=42,
            frames=128510,clock_cases=41,max_clock_change=622,action_changes=8,
            command_changes=89,interrupt_changes=85,blank_changes=64,max_blank_change=28))
        scanlines=[v for row in result["cases"]for v in row["timing"].get("clocks.tsv",[])
                   if v[-1]!=v[-2]]
        self.assertEqual(scanlines,[["10572","C23817",622,"174","175"]])
