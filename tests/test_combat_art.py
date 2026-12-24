"""Private Squall command, announcement and status animation checks."""
import unittest

from tools import combat_art as art


class CombatArt(unittest.TestCase):
    def test_spacing_only_changes_speech(self):
        narrow,wide=art.tiles(1),art.tiles(3)
        self.assertEqual(narrow[0],wide[0])
        self.assertNotEqual(narrow[1],wide[1])
        self.assertEqual([len(tile) for tile in narrow+wide],[256]*4)
        with self.assertRaisesRegex(ValueError,"spacing"):
            art.tiles(2)

    def test_wrong_parent_stops_before_edit(self):
        with self.assertRaisesRegex(ValueError,"Inventory"):
            art.edits(bytes(0x800000))

    @unittest.skipUnless(art.CART.is_file(),"needs private Inventory")
    def test_guards_and_paired_checksums(self):
        image=art.CART.read_bytes()
        art.source(image)
        for gap,digest in art.TRIAL.items():
            with self.subTest(gap=gap):
                chunks=art.edits(image,gap=gap)
                self.assertEqual([(p,len(b)) for p,b in chunks],
                                 [(0x3fe634,4),(0x3fee90,4),(0x5b5000,768)])
                trial=art.apply(image,gap=gap)
                self.assertEqual(art.r.sha(trial),digest)
                self.assertEqual(trial[0x2cbc7:0x2cc7c],image[0x2cbc7:0x2cc7c])
                for p in (0xffdc,0x40ffdc):
                    total=sum(trial)&65535
                    self.assertEqual(trial[p:p+4],art.struct.pack("<HH",total^65535,total))

    @unittest.skipUnless((art.ROOT/"paired/tight/ordinary-attack/10959-oam.bin").exists()
                         and art.CART.is_file(),"needs three private forest captures")
    def test_captures(self):
        self.assertEqual(art.verify(art.ROOT,art.CART.read_bytes()),
                         dict(forest_frames=2800,stun_frames=60,icon_frames=178,spell_mp=1,gaps=[1,3]))

    @unittest.skipUnless((art.ROOT/"paired/tight/11199-label.png").is_file(),"needs announcement")
    def test_speech_rejects_wrong_gap_or_unrelated_pixels(self):
        root=art.ROOT/"paired"
        before,after=[art.picture(root/key/"11199-label.png") for key in ("control","tight")]
        with self.assertRaisesRegex(ValueError,"speech"):
            art.bubble(before,after,3)
        after.putpixel((0,0),(255,42,0))
        with self.assertRaisesRegex(ValueError,"speech"):
            art.bubble(before,after,1)


if __name__=="__main__":
    unittest.main()
