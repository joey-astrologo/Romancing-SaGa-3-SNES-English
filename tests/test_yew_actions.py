"""The Yew comparison keeps its item and inventory changes on both sides."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import ash_actions as actions, yew


ROOT=yew.ROOT/"actions"


@unittest.skipUnless((yew.ROOT/"trial/test.sfc").is_file(),"requires the private Yew join")
class YewActions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control,cls.image=actions.yew_pair()

    def test_only_spells_differ(self):
        self.assertEqual(yew.r.sha(self.control),actions.YEW_CONTROL)
        self.assertEqual(yew.r.sha(self.image),yew.SHA)
        source=actions.CART.read_bytes()
        self.assertEqual(yew.join(self.control,source,actions.edits(source)),self.image)
        # Dropping only the action overlay must keep the entire item path
        # and both pieces of the compact attribute patch.
        for a,b in yew.ash.forest_outcome.ITEMS:
            self.assertEqual(self.control[a:b],self.image[a:b])
        for pc,chunk in yew.digits.edits(yew.digits.joined.CART.read_bytes()):
            self.assertEqual(self.control[pc:pc+len(chunk)],chunk)

    def test_explicit_pair(self):
        with self.assertRaisesRegex(ValueError,"Ash spell follow-up"):
            actions.verify(ROOT,self.control,self.image)
        with self.assertRaisesRegex(ValueError,"Wrong Yew action pair"):
            actions.verify(ROOT,actions.CART.read_bytes(),self.image,yew=True)

    @unittest.skipUnless((ROOT/"trial/c0/sha256.txt").is_file(),"requires Yew captures")
    def test_unknown_backdrop_rejected(self):
        with TemporaryDirectory() as folder:
            for name,sub in (("Squall",""),("Water of Life","c0")):
                original=ROOT/"trial"/sub
                pic=actions.art.picture(original/"command.png")
                # A one-bit change outside the menu cannot pass the frame guard.
                r,g,b=pic.getpixel((13,128))
                pic.putpixel((13,128),(r^1,g,b))
                pic.save(Path(folder)/"command.png")
                with self.assertRaisesRegex(ValueError,"prior command frame"):
                    actions.prior(Path(folder),original,name,yew=True)

    @unittest.skipUnless((ROOT/"trial/c0/sha256.txt").is_file() and (ROOT/"control/c0/sha256.txt").is_file(),
                         "requires complete paired Mesen evidence")
    def test_mesen(self):
        report=actions.verify(ROOT,self.control,self.image,yew=True)
        self.assertEqual(report["sha256"],yew.SHA)
        self.assertEqual((report["battle_frames"],report["gap"]),(14000,3))
        self.assertEqual([(r["name"],r["mp"],r["victory"]) for r in report["spells"]],
                         [("Wind Dart",1,11946),("Air Slash",1,11946),("Libation",3,12275)])


if __name__=="__main__":
    unittest.main()
