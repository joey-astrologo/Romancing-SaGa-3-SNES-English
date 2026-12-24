"""The spell-point abbreviation has its own tile on the battle panel."""
import unittest
from tools import combat_mp as mp


class CombatMP(unittest.TestCase):
    def test_mask_only_changes_first_two_columns(self):
        self.assertEqual(len(mp.JP),16)
        self.assertEqual(len(mp.MP),16)
        self.assertEqual([i for i,(a,b) in enumerate(zip(mp.JP,mp.MP)) if a!=b],[2,3,4,6,11])
        self.assertTrue(all((a^b)&63==0 for a,b in zip(mp.JP,mp.MP)))
        with self.assertRaisesRegex(ValueError,"Squall"):
            mp.apply(b"")

    @unittest.skipUnless(mp.art.CART.is_file(),"needs private Inventory")
    def test_scope(self):
        self.assertEqual(len(mp.terminology()),4)
        for gap in (1,3):
            image=mp.art.apply(mp.art.CART.read_bytes(),gap=gap)
            out=bytearray(mp.apply(image))
            self.assertEqual(out[mp.POS:mp.POS+16],mp.MP)
            for p,n in ((mp.POS,16),(0xffdc,4),(0x40ffdc,4)):
                out[p:p+n]=image[p:p+n]
            self.assertEqual(out,image)

    @unittest.skipUnless(mp.art.CART.is_file() and (mp.ROOT/"trial/cost/sha256.txt").is_file(),
                         "needs recorded cost trial")
    def test_state_and_pixels(self):
        for gap,path in ((3,mp.ROOT),(1,mp.art.ROOT/"mp-tight")):
            if gap==1 and not (path/"trial/cost/sha256.txt").is_file():
                continue
            with self.subTest(gap=gap):
                base=mp.art.apply(mp.art.CART.read_bytes(),gap=gap)
                control=mp.art.ROOT/"paired"/mp.art.SIDES[gap]
                self.assertEqual(mp.verify(path,base,control=control),
                                 dict(rom_bytes=5,pixels=7,spell_cost=1,available=6,after=5))

    @unittest.skipUnless((mp.ROOT/"trial/command.png").exists(),"needs MP command")
    def test_moved_number_fails(self):
        jp=mp.art.picture(mp.art.ROOT/"paired/trial/command.png")
        trial=mp.art.picture(mp.ROOT/"trial/command.png")
        trial.putpixel((212,20),(0,0,0))
        with self.assertRaisesRegex(ValueError,"cost"):
            mp.cost_frame(jp,trial)


if __name__=="__main__":
    unittest.main()
