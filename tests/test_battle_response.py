"""Action labels following a normal Defend turn."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
import shutil
from tools import battle_response as b


class BattleResponse(TestCase):
    def test_geometry(self):
        self.assertEqual([b.layout(b.shortcuts.FOLLOW[key][-1],row[2])[0]for key,row in b.META.items()],
                         [(3,5),(27,28),(9,9)])
        self.assertEqual([len(b.strip(key))for key in b.META],[480,448,352])
        with self.assertRaisesRegex(ValueError,"shortcut trial"):
            b.edits(b"")

    @skipUnless(b.CART.exists(),"requires the private shortcut trial")
    def test_fallback_only(self):
        image=b.CART.read_bytes()
        trial=b.apply(image)
        self.assertEqual(b.r.sha(trial),b.SHA)
        self.assertEqual(b.join(image),trial)
        edits=b.edits(image)
        self.assertEqual(edits[0],(0x3a5e47,bytes.fromhex("5c00625e")))
        self.assertEqual(image[0x3a5e47:0x3a5e4b],bytes.fromhex("5cdaaafe"))
        self.assertEqual(image[0x5b0000:0x5c0000],trial[0x5b0000:0x5c0000])
        self.assertEqual(image[0x5e6800:0x5e7000],trial[0x5e6800:0x5e7000])
        self.assertEqual(image[0x20000:0x30000],trial[0x20000:0x30000])
        reverse=[(i,image[i:i+len(payload)])for i,payload in edits]
        self.assertEqual(b.shortcuts.center.m.yew.join(trial,trial,reverse),image)
        with self.assertRaisesRegex(ValueError,"dispatch"):
            b.join(trial)

    @skipUnless(b.CART.exists(),"requires the private shortcut trial")
    def test_guard_even_unused_padding(self):
        image=bytearray(b.CART.read_bytes())
        image[0x5e62ff]^=1
        with self.assertRaisesRegex(ValueError,"storage"):
            b.join(bytes(image))

    @skipUnless((b.PAIR/"results.json").exists(),"requires private Defend recordings")
    def test_normal_outcomes(self):
        evidence=b.verify()
        self.assertEqual([v["visible"]for v in evidence["rows"]],
                         [[10688,10722],[10855,10889],[11328,11362]])
        self.assertEqual([v["clocks"]for v in evidence["rows"]],[31858,25118,20058])
        self.assertEqual(evidence["timing"],dict(video_samples=141,writes=270,changed=34,max_shift=36))
        self.assertEqual(evidence["defend"]["frames"],2800)

    @skipUnless((b.PAIR/"results.json").exists(),"requires private Defend recordings")
    def test_wrong_border(self):
        with TemporaryDirectory()as temp:
            left=b.PAIR/"control/defend"
            right=Path(temp)/"defend"
            shutil.copytree(b.PAIR/"trial/defend",right)
            p=right/"1-C2CC7C.bin"
            data=bytearray(p.read_bytes())
            data[0x319]^=4
            p.write_bytes(data)
            with self.assertRaisesRegex(ValueError,"staging"):
                b._stage(left,right,1,0x3792)

    @skipUnless((b.PAIR/"trial/assisted/b0/sha256.txt").exists(),"requires supplementary spell recordings")
    def test_previous_renderers(self):
        self.assertEqual(set(b.extras()),set(b.shortcuts.CASES)|set(b.SPELLS))
