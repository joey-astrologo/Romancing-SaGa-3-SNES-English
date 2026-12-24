"""Guard the menu and save preview together with the army conversation."""
import unittest
from tools import pine_party as p


class CombinedParty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=(p.speech.ROOT/"test.sfc").read_bytes()
        cls.image=p.build(cls.parent)

    def test_save_preview(self):
        self.assertEqual(p.r.sha(self.image),p.SHA)
        self.assertEqual(self.image[0x57f91:0x57f95],bytes.fromhex("2200755e"))
        for core in p.r.LIBRETRO:
            folder=f"safety/saves/{core}-save-elm"
            p.menu(p.ROOT/folder,"menu",core,None)
            for key in ("slots","saved"):
                self.assertEqual((p.ROOT/folder/(key+".png")).read_bytes(),
                                 (p.pine.ROOT/folder/(key+".png")).read_bytes())
        with self.assertRaises(ValueError):
            p.build(self.image)

    def test_party_and_recovery(self):
        data=p.digits.verify(p.ROOT/"party",self.parent,self.image,base=p.speech.SHA,candidate=p.SHA)
        self.assertEqual(data["snapshots"],316)
        self.assertEqual(data["transfers"]["bytes"],1216)

    def test_radom(self):
        self.assertEqual(p.verify_story(p.ROOT,self.image)["battle_frames"],7099)

    def test_names(self):
        self.assertEqual(set(p.check_names(p.ROOT,self.image)),{"Monika","Luna","WWWWWWWW"})
