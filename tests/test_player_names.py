"""Names integration contracts, including negative controls for adjacent fields."""
import unittest

from PIL import Image

from tools import battle_names, latest, names_preview, player_check, player_names, regression as r


class Names(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.commands,cls.guard,cls.trial = names_preview.builds()

    def test_patch_and_lineage(self):
        rom,image,audit,*_ = self.trial
        self.assertEqual(audit["player_parent"],r.sha(self.guard[1]))
        self.assertEqual(audit["guard_parent"],r.sha(self.commands[1]))
        self.assertEqual(r.sha(image),"fe17eff2683472a4dc5dc26c909220768b09126271082730547e8942428af189")
        patch = latest.ips(image,audit["spans"])
        self.assertEqual(r.sha(patch),"c3e2d8b6208d42131397787753a81ff2c05933d82ffa91605375b013f79f1f0f")
        self.assertEqual(latest.apply(rom,patch),image)
        self.assertEqual(audit["passages"],100)

    def test_stock_font_and_profile(self):
        rom,image = self.trial[:2]
        self.assertEqual(image[0x3f2001:0x3f2067],rom[0x3f2001:0x3f2067])
        self.assertEqual(image[0x3a5b16:0x3a5b1a],bytes.fromhex("5C 90 A3 C6"))
        self.assertEqual(image[0x595d4:0x595d7],bytes.fromhex("20 50 29"))
        self.assertEqual(image[0x5ce33:0x5ce36],bytes.fromhex("20 70 29"))
        self.assertEqual(image[0x58e2e:0x58e31],bytes.fromhex("20 80 29"))
        self.assertEqual(image[0x3d1480:0x3d14c0],rom[0x3d1480:0x3d14c0])
        self.assertEqual(self.guard[3:],self.trial[3:])

    def test_actor_control_differs_only_by_actor_patch(self):
        control = player_names.build(self.guard,battle=False)
        self.assertEqual(battle_names.apply(control[1]),self.trial[1])
        self.assertEqual(len(names_preview.core_cases()),36)

    def test_reject_overlapping_inputs(self):
        rom,image,audit,*rest = self.guard
        for pos,error in ((0x5CE33,"Overlapping"),(0x3A5B16,"Unexpected name"),(0x6A390,"Occupied")):
            with self.subTest(pos=pos):
                changed = image[:pos]+bytes([image[pos]^1])+image[pos+1:]
                with self.assertRaisesRegex(ValueError,error):
                    player_names.build((rom,changed,dict(audit,sha256=r.sha(changed)),*rest))

    def test_blended_pixels_preserve_one_column_strokes(self):
        frame = Image.new("RGB",(128,16),(181,173,148))
        for x in (1,2,5,8):
            frame.putpixel((x,1),(75,75,56))
        for x in (6,7):
            frame.putpixel((x,1),(2,2,2))
        self.assertEqual(player_check.pixels(frame,0,0,"bsnes"),{(1,1),(5,1),(6,1),(7,1)})
        frame.putpixel((8,1),(181,173,148))
        with self.assertRaisesRegex(ValueError,"blended"):
            player_check.pixels(frame,0,0,"bsnes")
