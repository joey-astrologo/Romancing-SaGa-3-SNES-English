"""Controller shortcut coverage in the ordinary first forest battle."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
import shutil

from tools import battle_shortcuts as b


class BattleShortcuts(TestCase):
    def test_parent_guard(self):
        with self.assertRaisesRegex(ValueError,"centered parent"):
            b.edits(b"")

    def test_label_geometry(self):
        for name,expected in (("Defend",38),("Flee",23)):
            self.assertEqual(b.brook.batch.width(name),expected)
            word=b.masks(name)
            self.assertEqual(len(word),192)
            edge=bytes.fromhex("fc85fc86")*4
            self.assertEqual(word[:16],edge)
            self.assertEqual(word[96:112],edge)

    @skipUnless(b.CART.exists(),"requires private centered build")
    def test_overlay_and_undo(self):
        base=b.CART.read_bytes()
        trial=b.apply(base)
        self.assertEqual(b.r.sha(trial),b.SHA)
        patches=b.edits(base)
        self.assertEqual([pos for pos,data in patches],[0x23c48,0x23c79,0x23d1a,0x5e6800,0x5e6a00])
        self.assertEqual([data.hex()for pos,data in patches[:3]],["2200685e","2200685e","2280685e"])
        for pos,data in patches[3:]:
            self.assertLessEqual(pos+len(data),0x5e6b80)
            self.assertEqual(base[pos:pos+len(data)],base[pos-0x400000:pos-0x400000+len(data)])
        self.assertEqual(base[0x23cd9:0x23cdd],trial[0x23cd9:0x23cdd])
        undo=[(pos,base[pos:pos+len(data)])for pos,data in patches]
        self.assertEqual(b.center.m.yew.join(trial,trial,undo),base)
        with self.assertRaisesRegex(ValueError,"centered parent"):
            b.apply(trial)

    @skipUnless((b.PAIR/"results.json").exists(),"requires private Mesen recordings")
    def test_full_evidence(self):
        data=b.verify()
        self.assertEqual(data["summary"],dict(frames=9460,draws=222,calls=49,video=784,
                          vblank_changes=446,vblank_max=32,max_clock=26470))
        self.assertEqual([r["name"]for r in data["remaining"]],
                         ["Conserve Strength","Wind Dart","Rapid Volley"])
        self.assertEqual([v["name"] for v in data["cases"]["skills"]["entries"][1::2]],
                         ["Parry","Parry","Artful Slash","Artful Slash","Demilune","Demilune"])
        self.assertEqual(data["cases"]["second"]["entries"][0]["uploads"],[10682,10683])

    @skipUnless((b.PAIR/"results.json").exists(),"requires private Mesen recordings")
    def test_vram_drift_rejected(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for side in ("control","trial"):
                shutil.copytree(b.PAIR/side/"flee",folder/side/"flee")
            file=folder/"trial/flee/video.bin"
            raw=bytearray(file.read_bytes())
            raw[0x1832]^=2
            file.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"upload mismatch"):
                b.compare(folder,"flee")

    @skipUnless((b.PAIR/"results.json").exists(),"requires private Mesen recordings")
    def test_random_cursor_drift_rejected(self):
        with TemporaryDirectory() as tmp:
            right=Path(tmp)/"spear"
            shutil.copytree(b.PAIR/"trial/spear",right)
            file=right/"state.bin"
            raw=bytearray(file.read_bytes())
            raw[2308*(10621-10401)+0x900]^=1
            file.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"game state"):
                b.state(b.PAIR/"control/spear",right,"spear")
